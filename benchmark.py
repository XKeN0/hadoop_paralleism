#!/usr/bin/env python3
"""
CST435 Assignment 2 — Upgraded Automated Hadoop Word Count Benchmark Runner

Compares:
  - Standalone single-process Python baseline (inside namenode container)
  - Hadoop YARN MapReduce Streaming across 1, 2, and 4 NodeManager containers

Upgrades in v2:
  - Configurable reduce tasks defaulting to worker count (mapreduce.job.reduces = workers)
  - Configurable split size defaulting to 32 MB (--split-mb 32)
  - Skips redundant Streaming combiner for in-mapper workloads; sets reduce slowstart=1.0
  - 5 measured runs per configuration + 1 discarded warm-up run (--runs 5 --warmup 1)
  - Clears HDFS output before and after every run
  - Verifies EVERY measured run (not only run 1) against standalone output (pass/fail in CSV)
  - Writes all new outputs into a dedicated folder (default: results/v2) without touching old results
  - Logs host, Docker, and Hadoop specs to environment_specs.md
"""
import argparse
import csv
import datetime
import re
import statistics
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
CODE_DIR = ROOT_DIR / "code"
DATA_DIR = ROOT_DIR / "data"
DEFAULT_OUTPUT_DIR = ROOT_DIR / "results" / "v2"
ALL_WORKERS = [
    "nodemanager1",
    "nodemanager2",
    "nodemanager3",
    "nodemanager4",
    "nodemanager5",
    "nodemanager6",
    "nodemanager7",
    "nodemanager8",
]
STREAMING_JAR = "/opt/hadoop-3.2.1/share/hadoop/tools/lib/hadoop-streaming-3.2.1.jar"
BACKEND = "compose"
STACK_NAME = "hadoop"

# Make local code/ scripts importable (e.g. log_environment)
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

MAPPER_SCRIPTS = {
    "inmapper": ["/code/mapper.py"],
    "naive": ["/code/mapper_naive.py"],
    "heavy": ["/code/mapper_heavy.py", "/code/text_processing.py"],
}


def run_cmd(cmd, check=True, capture=True):
    """Execute a subprocess command in the project root directory."""
    result = subprocess.run(
        cmd,
        cwd=str(ROOT_DIR),
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.STDOUT if capture else None,
        text=True,
    )
    if check and result.returncode != 0:
        out = result.stdout or ""
        raise RuntimeError(
            "Command failed (exit {}): {}\n{}".format(result.returncode, " ".join(cmd), out[-2000:])
        )
    return result


def ensure_datasets(sizes, vocab_size, source_file, regenerate):
    """Generate any missing local datasets in data/ (tiling >=1 GB from existing data when available)."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if regenerate:
        to_generate = list(sizes)
    else:
        to_generate = [s for s in sizes if not (DATA_DIR / "text_{}mb.txt".format(s)).exists()]

    if not to_generate:
        print("\n[1/4] All requested datasets already exist in data/ (use --regenerate to rebuild).")
        return

    # Use fast streaming tiling from data/text_500mb.txt for >=1024 MB sizes when not regenerating from scratch
    large_to_tile = []
    small_to_gen = []
    has_500mb = (DATA_DIR / "text_500mb.txt").exists()
    for s in to_generate:
        if s >= 1024 and has_500mb and not regenerate and not source_file:
            large_to_tile.append(s)
        else:
            small_to_gen.append(s)

    if small_to_gen:
        print("\n[1/4] Generating datasets: {} MB ...".format(small_to_gen))
        cmd = [
            sys.executable,
            str(CODE_DIR / "generate_dataset.py"),
            "--sizes",
        ] + [str(s) for s in small_to_gen] + ["--vocab-size", str(vocab_size)]
        if source_file:
            cmd += ["--source-file", str(source_file)]
        run_cmd(cmd, check=True, capture=False)

    if large_to_tile:
        print("\n[1/4] Building large datasets from existing data: {} MB ...".format(large_to_tile))
        cmd = [
            sys.executable,
            str(CODE_DIR / "build_large_datasets.py"),
            "--sizes",
        ] + [str(s) for s in large_to_tile]
        run_cmd(cmd, check=True, capture=False)


def resolve_container(service_name):
    """Return the container name (compose) or running container ID (swarm) for a service."""
    if BACKEND == "compose":
        return service_name
    res = run_cmd(
        [
            "docker",
            "ps",
            "-q",
            "-f",
            "label=com.docker.swarm.service.name={}_{}".format(STACK_NAME, service_name),
            "-f",
            "status=running",
        ],
        check=False,
    )
    if res.returncode == 0:
        ids = [ln.strip() for ln in res.stdout.splitlines() if ln.strip()]
        if ids:
            return ids[0]
    raise RuntimeError(
        "No running Docker Swarm container found for service '{}_{}'. "
        "Ensure you are running on the Swarm manager node and the stack is deployed.".format(
            STACK_NAME, service_name
        )
    )


def stop_all_workers():
    """Stop all YARN NodeManagers so HDFS uploads and standalone runs are uncontested."""
    print("\n--- Stopping YARN NodeManagers to free RAM for HDFS upload & standalone baseline ---")
    if BACKEND == "swarm":
        scale_args = ["{}_{}=0".format(STACK_NAME, w) for w in ALL_WORKERS]
        run_cmd(["docker", "service", "scale", "--detach"] + scale_args, check=False)
        deadline = time.time() + 45
        while time.time() < deadline:
            cnt = get_running_nodemanagers()
            if cnt == 0:
                return
            time.sleep(3)
        return
    run_cmd(["docker", "compose", "stop"] + ALL_WORKERS, check=False)


def ensure_hdfs_datasets(sizes, split_mb, replication=None):
    """Upload datasets to HDFS with the requested block size (skipping exact matches)."""
    print("\n[2/4] Waiting for HDFS NameNode to exit safe mode and uploading datasets (/datasets) ...")
    nn = resolve_container("namenode")
    run_cmd(["docker", "exec", "-e", "HADOOP_CLIENT_OPTS=-Xmx256m", nn, "hdfs", "dfsadmin", "-safemode", "wait"])
    run_cmd(["docker", "exec", "-e", "HADOOP_CLIENT_OPTS=-Xmx256m", nn, "hdfs", "dfs", "-mkdir", "-p", "/datasets"])
    block_bytes = split_mb * 1024 * 1024

    for size_mb in sizes:
        fname = "text_{}mb.txt".format(size_mb)
        local_bytes = (DATA_DIR / fname).stat().st_size
        hdfs_path = "/datasets/{}".format(fname)
        check = run_cmd(
            ["docker", "exec", "-e", "HADOOP_CLIENT_OPTS=-Xmx256m", nn, "hdfs", "dfs", "-stat", "%b %o", hdfs_path],
            check=False,
        )
        if check.returncode == 0:
            stat_lines = [
                ln.strip() for ln in check.stdout.splitlines() if re.match(r"^\d+\s+\d+$", ln.strip())
            ]
            if stat_lines:
                hdfs_bytes, hdfs_block = map(int, stat_lines[-1].split())
                if hdfs_bytes == local_bytes and hdfs_block == block_bytes:
                    print(
                        "  - {} already in HDFS ({:.2f} MB, {} MB blocks)".format(
                            hdfs_path, local_bytes / 1048576.0, split_mb
                        )
                    )
                    continue

        # Use replication=1 for very large datasets (>500 MB) unless explicitly overridden,
        # preventing Docker Desktop virtual disk exhaustion on hosts with limited C: space.
        rep = replication if replication is not None else (1 if size_mb > 500 else 2)
        print(
            "  - Uploading {} ({:.2f} MB) to HDFS ({} MB blocks, replication={}) ...".format(
                fname, local_bytes / 1048576.0, split_mb, rep
            )
        )
        t0 = time.perf_counter()
        run_cmd(
            [
                "docker",
                "exec",
                "-e",
                "HADOOP_CLIENT_OPTS=-Xmx256m",
                nn,
                "hdfs",
                "dfs",
                "-D",
                "dfs.blocksize={}".format(block_bytes),
                "-D",
                "dfs.replication={}".format(rep),
                "-put",
                "-f",
                "/data/" + fname,
                hdfs_path,
            ]
        )
        print("    Uploaded in {:.2f}s".format(time.perf_counter() - t0))


def get_running_nodemanagers():
    """Count currently RUNNING YARN NodeManagers reported by ResourceManager."""
    rm = resolve_container("resourcemanager")
    res = run_cmd(["docker", "exec", rm, "yarn", "node", "-list"], check=False)
    if res.returncode != 0:
        return -1
    count = 0
    for line in res.stdout.splitlines():
        if re.search(r"\bRUNNING\b", line):
            count += 1
    return count


def set_worker_count(target_workers, timeout_sec=120):
    """Start exactly target_workers NodeManagers and wait until YARN registers them."""
    active = ALL_WORKERS[:target_workers]
    inactive = ALL_WORKERS[target_workers:]
    print("\n--- Scaling YARN cluster to {} worker(s): {} ---".format(target_workers, ", ".join(active)))

    if BACKEND == "swarm":
        timeout_sec = max(timeout_sec, 180)
        scale_args = (
            ["{}_{}=1".format(STACK_NAME, w) for w in active]
            + ["{}_{}=0".format(STACK_NAME, w) for w in inactive]
        )
        run_cmd(["docker", "service", "scale", "--detach"] + scale_args, check=True)
    else:
        if inactive:
            run_cmd(["docker", "compose", "stop"] + inactive, check=False)
        run_cmd(["docker", "compose", "up", "-d", "--no-deps"] + active, check=True)

    deadline = time.time() + timeout_sec
    last_count = -1
    while time.time() < deadline:
        cnt = get_running_nodemanagers()
        if cnt != last_count:
            print("  Active YARN NodeManagers: {} (waiting for {})".format(cnt, target_workers))
            last_count = cnt
        if cnt == target_workers:
            return
        time.sleep(3)

    raise TimeoutError(
        "Timed out waiting for {} active YARN NodeManagers (last seen: {}).".format(
            target_workers, last_count
        )
    )


def save_top_words_report(output_dir, size_mb, total_words, unique_words, top20_str, suffix):
    """Save a Markdown table of the top 20 most frequent words for a dataset."""
    if not top20_str:
        return
    output_dir.mkdir(parents=True, exist_ok=True)
    pairs = []
    for item in top20_str.split(","):
        item = item.strip()
        if ":" in item:
            w, c = item.rsplit(":", 1)
            pairs.append((w.strip(), int(c.strip())))

    lines = [
        "# Top 20 Word Frequencies ({} MB Dataset)".format(size_mb),
        "",
        "- **Total Words:** {:,}".format(total_words),
        "- **Unique Words:** {:,}".format(unique_words),
        "",
        "| Rank | Word | Count | Share (%) |",
        "|---:|---|---:|---:|",
    ]
    for rank, (w, c) in enumerate(pairs, start=1):
        share = (c / total_words * 100.0) if total_words > 0 else 0.0
        lines.append("| {} | `{}` | {:,} | {:.2f}% |".format(rank, w, c, share))

    out_path = output_dir / "top_words_{}mb{}.md".format(size_mb, suffix)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def resolve_standalone_image():
    """Inspect the running namenode container image, falling back to the default tag."""
    try:
        nn = resolve_container("namenode")
        res = run_cmd(["docker", "inspect", "--format", "{{.Config.Image}}", nn], check=False)
        if res.returncode == 0:
            img = res.stdout.strip().splitlines()
            if img and img[0].strip():
                return img[0].strip()
    except Exception:
        pass
    return "cst435-hadoop-namenode:latest"


def run_standalone(
    size_mb,
    run_idx,
    output_dir,
    suffix,
    workload="light",
    is_warmup=False,
    procs=1,
    mem_limit="1536m",
):
    """Run the standalone Python baseline in an isolated container matching 1 worker node's spec."""
    fname = "/data/text_{}mb.txt".format(size_mb)
    out_file = "/data/standalone_out_{}mb_{}.txt".format(size_mb, workload)
    t0 = time.perf_counter()
    res = run_cmd(
        [
            "docker",
            "run",
            "--rm",
            "--cpus",
            str(procs),
            "--memory",
            str(mem_limit),
            "--entrypoint",
            "python3",
            "-v",
            "{}:/code:ro".format(CODE_DIR),
            "-v",
            "{}:/data".format(DATA_DIR),
            resolve_standalone_image(),
            "/code/standalone_wordcount.py",
            fname,
            out_file,
            "--workload",
            workload,
            "--procs",
            str(procs),
        ],
        check=True,
    )
    wall_sec = time.perf_counter() - t0

    internal_sec = wall_sec
    unique_words = 0
    total_words = 0
    top20_str = ""
    for line in res.stdout.splitlines():
        if line.startswith("ELAPSED_SEC="):
            internal_sec = float(line.split("=", 1)[1])
        elif line.startswith("UNIQUE_WORDS="):
            unique_words = int(line.split("=", 1)[1])
        elif line.startswith("TOTAL_WORDS="):
            total_words = int(line.split("=", 1)[1])
        elif line.startswith("TOP20="):
            top20_str = line.split("=", 1)[1]
        elif line.startswith("TOP10=") and not top20_str:
            top20_str = line.split("=", 1)[1]

    tag = "warmup (discarded)" if is_warmup else "run {}".format(run_idx)
    if (not is_warmup) and run_idx == 1 and top20_str:
        save_top_words_report(output_dir, size_mb, total_words, unique_words, top20_str, suffix)

    print(
        "  [Standalone {} {}p] {} MB | {} | time={:.2f}s | words={:,} (unique={:,})".format(
            workload, procs, size_mb, tag, internal_sec, total_words, unique_words
        )
    )
    return {
        "mode": "standalone",
        "mapper": "standalone",
        "workers": 0,
        "size_mb": size_mb,
        "run": run_idx,
        "elapsed_sec": round(internal_sec, 3),
        "map_tasks": 0,
        "reduce_tasks": 0,
        "map_input_records": 0,
        "map_output_records": 0,
        "combine_input_records": 0,
        "combine_output_records": 0,
        "reduce_shuffle_bytes": 0,
        "map_time_ms": 0,
        "reduce_time_ms": 0,
        "cpu_time_ms": 0,
        "output_records": unique_words,
        "verified": "baseline",
    }


def verify_hadoop_output(size_mb, hdfs_output, workload="light"):
    """Compare Hadoop HDFS part-* counts word-for-word against standalone output."""
    standalone_file = "/data/standalone_out_{}mb_{}.txt".format(size_mb, workload)
    py_verify = "\n".join(
        [
            "import subprocess, sys",
            "def load_lines(it):",
            "    d = {}",
            "    for ln in it:",
            "        if '\\t' in ln:",
            "            k, v = ln.rstrip('\\r\\n').split('\\t', 1)",
            "            d[k] = int(v)",
            "    return d",
            "with open(sys.argv[1], encoding='utf-8') as f:",
            "    s = load_lines(f)",
            "raw = subprocess.check_output(['hdfs', 'dfs', '-cat', sys.argv[2] + '/part-*']).decode('utf-8')",
            "h = load_lines(raw.splitlines())",
            "if s == h:",
            "    print('VERIFY_OK keys={} total={}'.format(len(h), sum(h.values())))",
            "else:",
            "    diff = set(s.keys()) ^ set(h.keys())",
            "    mismatch = [k for k in s if k in h and s[k] != h[k]][:5]",
            "    print('VERIFY_FAIL standalone_keys={} hadoop_keys={} missing_or_extra={} mismatched={}'.format(len(s), len(h), len(diff), mismatch))",
            "    sys.exit(2)",
        ]
    )
    res = run_cmd(
        ["docker", "exec", resolve_container("namenode"), "python3", "-c", py_verify, standalone_file, hdfs_output],
        check=False,
    )
    if res.returncode == 0 and "VERIFY_OK" in res.stdout:
        return "pass"
    print("    [!] Verification failed: {}".format(res.stdout.strip()))
    return "fail"


def clear_hdfs_path(hdfs_path):
    """Delete an HDFS path cleanly (used before and after every MapReduce run)."""
    run_cmd(["docker", "exec", resolve_container("namenode"), "hdfs", "dfs", "-rm", "-r", "-f", hdfs_path], check=False)


def parse_counter(output, pattern):
    """Extract an integer MapReduce counter from Hadoop CLI output."""
    m = re.search(pattern, output)
    return int(m.group(1)) if m else 0


def run_hadoop_job(
    size_mb,
    workers,
    run_idx,
    split_mb,
    reduces,
    mapper_kind,
    multiple_mappers,
    do_verify,
    use_combiner,
    workload="light",
    is_warmup=False,
):
    """Execute one Hadoop Streaming job, verify its output, and clean HDFS output."""
    hdfs_input = "/datasets/text_{}mb.txt".format(size_mb)
    run_tag = "warmup" if is_warmup else "r{}".format(run_idx)
    hdfs_output = "/benchmarks/out_{}mb_{}_{}w_{}".format(size_mb, mapper_kind, workers, run_tag)
    split_bytes = split_mb * 1024 * 1024
    mapper_files = MAPPER_SCRIPTS[mapper_kind]
    mapper_basename = Path(mapper_files[0]).name
    files_arg = ",".join(mapper_files + ["/code/reducer.py"])

    # Clear HDFS output before the run so previous runs never interfere
    clear_hdfs_path(hdfs_output)

    # Only attach a separate Streaming combiner when needed (naive mapper or explicit flag).
    # In-mapper combining already aggregates keys locally, so a separate combiner wastes a JVM/Python pipe.
    combiner_flag = "-combiner 'python3 reducer.py' " if use_combiner else ""

    # Setting reduce slowstart=1.0 prevents reduce tasks from occupying worker container slots
    # while map tasks are still running (important when reduces == workers on a small cluster).
    hadoop_cmd = (
        "hadoop jar {jar} "
        "-D mapreduce.input.fileinputformat.split.maxsize={split_bytes} "
        "-D mapreduce.job.reduces={reduces} "
        "-D mapreduce.job.reduce.slowstart.completedmaps=1.0 "
        "-files {files_arg} "
        "-mapper 'python3 {mapper_basename}' "
        "{combiner_flag}"
        "-reducer 'python3 reducer.py' "
        "-input {inp} -output {out}"
    ).format(
        jar=STREAMING_JAR,
        split_bytes=split_bytes,
        reduces=reduces,
        files_arg=files_arg,
        mapper_basename=mapper_basename,
        combiner_flag=combiner_flag,
        inp=hdfs_input,
        out=hdfs_output,
    )

    t0 = time.perf_counter()
    res = run_cmd(["docker", "exec", resolve_container("namenode"), "sh", "-c", hadoop_cmd], check=True)
    elapsed_sec = time.perf_counter() - t0

    map_tasks = parse_counter(res.stdout, r"Launched map tasks=(\d+)")
    reduce_tasks = parse_counter(res.stdout, r"Launched reduce tasks=(\d+)")
    map_in = parse_counter(res.stdout, r"Map input records=(\d+)")
    map_out = parse_counter(res.stdout, r"Map output records=(\d+)")
    comb_in = parse_counter(res.stdout, r"Combine input records=(\d+)")
    comb_out = parse_counter(res.stdout, r"Combine output records=(\d+)")
    shuffle_bytes = parse_counter(res.stdout, r"Reduce shuffle bytes=(\d+)")
    map_time_ms = parse_counter(res.stdout, r"Total time spent by all map tasks \(ms\)=(\d+)")
    reduce_time_ms = parse_counter(res.stdout, r"Total time spent by all reduce tasks \(ms\)=(\d+)")
    cpu_time_ms = parse_counter(res.stdout, r"CPU time spent \(ms\)=(\d+)")
    out_records = parse_counter(res.stdout, r"Reduce output records=(\d+)")

    # Verify EVERY measured run against the standalone baseline
    verified = "warmup" if is_warmup else "skipped"
    if (not is_warmup) and do_verify:
        verified = verify_hadoop_output(size_mb, hdfs_output, workload=workload)

    # Clear HDFS output after verification so disk space stays clean between runs
    clear_hdfs_path(hdfs_output)

    mode_name = "hadoop_{}_{}w".format(mapper_kind, workers) if multiple_mappers else "hadoop_{}w".format(workers)
    label = "warmup (discarded)" if is_warmup else "run {}".format(run_idx)

    print(
        "  [Hadoop {} {}w] {} MB | {} | time={:.2f}s | maps={} reduces={} | map_out={:,} | shuffle={:.2f} MB | unique={:,} | verify={}".format(
            mapper_kind,
            workers,
            size_mb,
            label,
            elapsed_sec,
            map_tasks,
            reduce_tasks,
            map_out,
            shuffle_bytes / 1048576.0,
            out_records,
            verified,
        )
    )
    return {
        "mode": mode_name,
        "mapper": mapper_kind,
        "workers": workers,
        "size_mb": size_mb,
        "run": run_idx,
        "elapsed_sec": round(elapsed_sec, 3),
        "map_tasks": map_tasks,
        "reduce_tasks": reduce_tasks,
        "map_input_records": map_in,
        "map_output_records": map_out,
        "combine_input_records": comb_in,
        "combine_output_records": comb_out,
        "reduce_shuffle_bytes": shuffle_bytes,
        "map_time_ms": map_time_ms,
        "reduce_time_ms": reduce_time_ms,
        "cpu_time_ms": cpu_time_ms,
        "output_records": out_records,
        "verified": verified,
    }


def format_mode_label(mode, mapper_kind, workers, multiple_mappers):
    if mode == "standalone":
        return "Standalone Python (1 container)"
    unit = "NodeManager" if workers == 1 else "NodeManagers"
    if multiple_mappers:
        return "Hadoop YARN [{}] ({} {})".format(mapper_kind, workers, unit)
    return "Hadoop YARN ({} {})".format(workers, unit)


def save_outputs(rows, sizes, workers_list, mapper_kinds, output_dir, suffix):
    """Write raw CSV (preserving exact 18 columns) and a Markdown summary table."""
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "benchmark{}_results.csv".format(suffix)
    fieldnames = [
        "mode",
        "mapper",
        "workers",
        "size_mb",
        "run",
        "elapsed_sec",
        "map_tasks",
        "reduce_tasks",
        "map_input_records",
        "map_output_records",
        "combine_input_records",
        "combine_output_records",
        "reduce_shuffle_bytes",
        "map_time_ms",
        "reduce_time_ms",
        "cpu_time_ms",
        "output_records",
        "verified",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    multiple_mappers = len(mapper_kinds) > 1
    grouped = defaultdict(list)
    for r in rows:
        grouped[(r["size_mb"], r["mode"])].append(r)

    modes_order = ["standalone"]
    for mk in mapper_kinds:
        for w in workers_list:
            modes_order.append("hadoop_{}_{}w".format(mk, w) if multiple_mappers else "hadoop_{}w".format(w))

    md_lines = [
        "# CST435 Hadoop MapReduce Performance Benchmark Results",
        "",
        "## Execution Time (Median), Speedup & Efficiency Summary",
        "",
        "| Dataset (MB) | Configuration | Median Time (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Speedup vs Standalone | Efficiency (%) | Map / Reduce Tasks | Verified |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]

    for size_mb in sizes:
        standalone_runs = grouped.get((size_mb, "standalone"), [])
        standalone_med = statistics.median(r["elapsed_sec"] for r in standalone_runs) if standalone_runs else None

        h1_by_mapper = {}
        for mk in mapper_kinds:
            m1_key = "hadoop_{}_1w".format(mk) if multiple_mappers else "hadoop_1w"
            m1_runs = grouped.get((size_mb, m1_key), [])
            if m1_runs:
                h1_by_mapper[mk] = statistics.median(r["elapsed_sec"] for r in m1_runs)

        for mode in modes_order:
            mode_rows = grouped.get((size_mb, mode), [])
            if not mode_rows:
                continue
            times = [r["elapsed_sec"] for r in mode_rows]
            med_t = statistics.median(times)
            std_t = statistics.stdev(times) if len(times) > 1 else 0.0
            throughput = size_mb / med_t if med_t > 0 else 0.0
            mk = mode_rows[0]["mapper"]
            w = mode_rows[0]["workers"]
            maps = mode_rows[0]["map_tasks"]
            reds = mode_rows[0]["reduce_tasks"]
            label = format_mode_label(mode, mk, w, multiple_mappers)

            ver_list = [r["verified"] for r in mode_rows]
            if mode == "standalone":
                ver_str = "baseline"
                speedup_1w_str = "-"
                speedup_sa_str = "1.00x"
                eff_str = "-"
                tasks_str = "-"
            else:
                pass_count = sum(1 for v in ver_list if v == "pass")
                fail_count = sum(1 for v in ver_list if v == "fail")
                if fail_count > 0:
                    ver_str = "FAIL ({}/{} pass)".format(pass_count, len(ver_list))
                elif pass_count == len(ver_list):
                    ver_str = "pass ({}/{})".format(pass_count, len(ver_list))
                else:
                    ver_str = "{}/{} pass".format(pass_count, len(ver_list))

                h1_med = h1_by_mapper.get(mk)
                if h1_med and med_t > 0:
                    sp = h1_med / med_t
                    eff = (sp / w) * 100.0
                    speedup_1w_str = "{:.2f}x".format(sp)
                    eff_str = "{:.1f}%".format(eff)
                else:
                    speedup_1w_str = "-"
                    eff_str = "-"
                speedup_sa_str = "{:.2f}x".format(standalone_med / med_t) if (standalone_med and med_t > 0) else "-"
                tasks_str = "{} / {}".format(maps, reds)

            md_lines.append(
                "| {} | {} | {:.2f} | {:.2f} | {:.2f} | {} | {} | {} | {} | {} |".format(
                    size_mb,
                    label,
                    med_t,
                    std_t,
                    throughput,
                    speedup_1w_str,
                    speedup_sa_str,
                    eff_str,
                    tasks_str,
                    ver_str,
                )
            )

    md_text = "\n".join(md_lines) + "\n"
    md_path = output_dir / "benchmark{}_summary.md".format(suffix)
    md_path.write_text(md_text, encoding="utf-8")

    print("\n" + "=" * 72)
    print(md_text)
    print("Saved raw CSV:      {}".format(csv_path))
    print("Saved Markdown:     {}".format(md_path))
    return csv_path


def run_post_analysis(csv_path, output_dir, suffix):
    """Invoke code/analyze_results.py to generate median/std/outlier/speedup tables."""
    analyze_script = CODE_DIR / "analyze_results.py"
    if not analyze_script.exists():
        return
    prefix = "analysis" + suffix
    res = run_cmd(
        [
            sys.executable,
            str(analyze_script),
            "--input",
            str(csv_path),
            "--output-dir",
            str(output_dir),
            "--prefix",
            prefix,
        ],
        check=False,
    )
    if res.returncode == 0:
        print(res.stdout.strip())
    else:
        print("Warning: post-analysis failed: {}".format(res.stdout.strip()))


def generate_charts(csv_path, output_dir, suffix):
    plot_script = CODE_DIR / "plot_results.py"
    if not plot_script.exists():
        return
    charts_dir = output_dir / ("charts" + suffix)
    res = run_cmd(
        [sys.executable, str(plot_script), "--input", str(csv_path), "--output-dir", str(charts_dir)],
        check=False,
    )
    if res.returncode == 0:
        print(res.stdout.strip())
    else:
        print("Skipping chart generation (matplotlib unavailable or plot failed): {}".format(res.stdout.strip()))


def parse_reduces_for_workers(reduces_arg, workers):
    """Resolve --reduces ('auto' -> equal to worker count, or an explicit positive integer)."""
    if str(reduces_arg).lower() == "auto":
        return workers
    val = int(reduces_arg)
    if val < 1:
        raise ValueError("--reduces must be 'auto' or >= 1")
    return val


def main():
    parser = argparse.ArgumentParser(description="Run CST435 Hadoop single vs multi-container benchmarks.")
    parser.add_argument("--sizes", nargs="+", type=int, default=[50, 200, 500], help="Dataset sizes in MB")
    parser.add_argument("--workers", nargs="+", type=int, default=[1, 2, 4], help="Worker counts (1-4)")
    parser.add_argument("--runs", type=int, default=5, help="Number of measured trials per configuration (default: 5)")
    parser.add_argument("--warmup", type=int, default=1, help="Number of discarded warm-up runs per config (default: 1)")
    parser.add_argument("--split-mb", type=int, default=32, help="Max input split size in MB (default: 32)")
    parser.add_argument(
        "--reduces",
        default="auto",
        help="Number of reduce tasks: 'auto' sets reduces = worker count (default), or pass an integer",
    )
    parser.add_argument(
        "--workload",
        choices=["light", "heavy"],
        default="light",
        help="Workload type: 'light' (default word count) or 'heavy' (regex + stop-words + stemming)",
    )
    parser.add_argument(
        "--mapper",
        choices=["inmapper", "naive", "both"],
        default="inmapper",
        help="Mapper implementation for light workload (default: inmapper; heavy always uses mapper_heavy.py)",
    )
    parser.add_argument(
        "--use-combiner",
        action="store_true",
        help="Force Hadoop Streaming -combiner even for in-mapper workloads (always enabled for naive)",
    )
    parser.add_argument(
        "--hdfs-replication",
        type=int,
        default=None,
        help="Override HDFS replication factor for uploaded datasets (default: 2 for <=500 MB, 1 for >500 MB)",
    )
    parser.add_argument(
        "--output-dir",
        default=str(DEFAULT_OUTPUT_DIR),
        help="Directory for new benchmark outputs (default: results/v2; preserves existing results/)",
    )
    parser.add_argument("--vocab-size", type=int, default=5000, help="Synthetic vocabulary size (default: 5000)")
    parser.add_argument("--source-file", default=None, help="Optional real text corpus for generate_dataset.py")
    parser.add_argument("--regenerate", action="store_true", help="Force regeneration of local datasets")
    parser.add_argument("--tag", default="", help="Optional filename tag (e.g. --tag light)")
    parser.add_argument("--timestamp", action="store_true", help="Append timestamp to output filenames")
    parser.add_argument("--skip-standalone", action="store_true", help="Skip standalone Python baseline")
    parser.add_argument("--skip-hadoop", action="store_true", help="Skip Hadoop YARN benchmarks")
    parser.add_argument("--skip-verify", action="store_true", help="Skip HDFS vs standalone output verification")
    parser.add_argument("--no-plots", action="store_true", help="Skip generating PNG performance charts")
    parser.add_argument(
        "--backend",
        choices=["compose", "swarm"],
        default="compose",
        help="Deployment backend: 'compose' (single-host Docker Compose) or 'swarm' (multi-machine Docker Swarm)",
    )
    parser.add_argument(
        "--stack",
        default="hadoop",
        help="Docker Swarm stack name (used when --backend swarm; default: hadoop)",
    )
    parser.add_argument(
        "--standalone-procs",
        type=int,
        default=0,
        help="Worker processes & CPUs for standalone container (0 = auto: 4 for swarm, 2 for compose)",
    )
    parser.add_argument(
        "--standalone-mem",
        default="",
        help="Memory limit for standalone container (empty = auto: 2560m for swarm, 1536m for compose)",
    )
    parser.add_argument(
        "--quick",
        action="store_true",
        help="Quick verification run (50 MB, 1 and 2 workers, 1 warm-up + 2 measured runs)",
    )
    args = parser.parse_args()

    global BACKEND, STACK_NAME
    BACKEND = args.backend
    STACK_NAME = args.stack

    standalone_procs = args.standalone_procs if args.standalone_procs > 0 else (4 if BACKEND == "swarm" else 2)
    standalone_mem = args.standalone_mem.strip() if args.standalone_mem.strip() else ("2560m" if BACKEND == "swarm" else "1536m")

    if args.quick:
        args.sizes = [50]
        args.workers = [1, 2]
        args.runs = 2
        args.warmup = 1

    for w in args.workers:
        if w < 1 or w > len(ALL_WORKERS):
            raise ValueError("Worker count must be between 1 and {}".format(len(ALL_WORKERS)))

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Log host, Docker, and Hadoop environment specs into the new output directory
    try:
        import log_environment

        specs_path = log_environment.write_specs_report(
            output_dir / "environment_specs.md",
            backend=BACKEND,
            stack=STACK_NAME,
            standalone_procs=standalone_procs,
            standalone_mem=standalone_mem,
        )
        print("Logged deployment environment specs to {}".format(specs_path))
    except Exception as exc:
        print("Warning: could not log environment specs ({})".format(exc))

    if args.workload == "heavy":
        mapper_kinds = ["heavy"]
    else:
        mapper_kinds = ["inmapper", "naive"] if args.mapper == "both" else [args.mapper]
    multiple_mappers = len(mapper_kinds) > 1

    suffix_parts = []
    if args.tag:
        clean_tag = re.sub(r"[^A-Za-z0-9_-]+", "_", args.tag.strip())
        if clean_tag:
            suffix_parts.append(clean_tag)
    if args.timestamp:
        suffix_parts.append(datetime.datetime.now().strftime("%Y%m%d_%H%M%S"))
    suffix = ("_" + "_".join(suffix_parts)) if suffix_parts else ""

    ensure_datasets(args.sizes, args.vocab_size, args.source_file, args.regenerate)
    if not args.skip_hadoop or not args.skip_standalone:
        stop_all_workers()
    if not args.skip_hadoop:
        ensure_hdfs_datasets(args.sizes, args.split_mb, replication=args.hdfs_replication)

    rows = []

    if not args.skip_standalone:
        print(
            "\n[3/4] Running standalone Python baseline ({} workload, {} procs, {} RAM) in isolated container ...".format(
                args.workload, standalone_procs, standalone_mem
            )
        )
        for size_mb in args.sizes:
            for _ in range(args.warmup):
                run_standalone(
                    size_mb,
                    0,
                    output_dir,
                    suffix,
                    workload=args.workload,
                    is_warmup=True,
                    procs=standalone_procs,
                    mem_limit=standalone_mem,
                )
            for run_idx in range(1, args.runs + 1):
                rows.append(
                    run_standalone(
                        size_mb,
                        run_idx,
                        output_dir,
                        suffix,
                        workload=args.workload,
                        is_warmup=False,
                        procs=standalone_procs,
                        mem_limit=standalone_mem,
                    )
                )

    if not args.skip_hadoop:
        print("\n[4/4] Running Hadoop YARN Streaming benchmarks ({} workload) ...".format(args.workload))
        do_verify = (not args.skip_standalone) and (not args.skip_verify)
        for w in args.workers:
            set_worker_count(w)
            reduces = parse_reduces_for_workers(args.reduces, w)
            for mk in mapper_kinds:
                use_comb = args.use_combiner or (mk == "naive")
                for size_mb in args.sizes:
                    for _ in range(args.warmup):
                        run_hadoop_job(
                            size_mb,
                            w,
                            0,
                            args.split_mb,
                            reduces,
                            mk,
                            multiple_mappers,
                            do_verify=False,
                            use_combiner=use_comb,
                            workload=args.workload,
                            is_warmup=True,
                        )
                    for run_idx in range(1, args.runs + 1):
                        rows.append(
                            run_hadoop_job(
                                size_mb,
                                w,
                                run_idx,
                                args.split_mb,
                                reduces,
                                mk,
                                multiple_mappers,
                                do_verify=do_verify,
                                use_combiner=use_comb,
                                workload=args.workload,
                                is_warmup=False,
                            )
                        )

    csv_path = save_outputs(rows, args.sizes, args.workers, mapper_kinds, output_dir, suffix)
    run_post_analysis(csv_path, output_dir, suffix)
    if not args.no_plots:
        generate_charts(csv_path, output_dir, suffix)


if __name__ == "__main__":
    main()
