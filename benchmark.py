#!/usr/bin/env python3
"""
CST435 Assignment 2 — Automated Hadoop Word Count Benchmark Runner

Compares:
  - Standalone single-machine Python baseline (inside namenode container)
  - Hadoop YARN MapReduce Streaming across 1, 2, and 4 NodeManager containers

Outputs:
  - results/benchmark_results.csv  (raw per-run timings and Hadoop counters)
  - results/benchmark_summary.md   (averaged report-ready Markdown tables)
"""
import argparse
import csv
import os
import re
import statistics
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
RESULTS_DIR = ROOT_DIR / "results"
ALL_WORKERS = ["nodemanager1", "nodemanager2", "nodemanager3", "nodemanager4"]
STREAMING_JAR = "/opt/hadoop-3.2.1/share/hadoop/tools/lib/hadoop-streaming-3.2.1.jar"


def run_cmd(cmd, check=True, capture=True):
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


def ensure_datasets(sizes):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    missing = [s for s in sizes if not (DATA_DIR / "text_{}mb.txt".format(s)).exists()]
    if missing:
        print("\n[1/4] Generating missing datasets: {} MB ...".format(missing))
        cmd = [sys.executable, str(ROOT_DIR / "code" / "generate_dataset.py"), "--sizes"] + [
            str(s) for s in missing
        ]
        run_cmd(cmd, check=True, capture=False)
    else:
        print("\n[1/4] All requested datasets already exist in data/.")


def ensure_hdfs_datasets(sizes, split_mb):
    print("\n[2/4] Waiting for HDFS NameNode to exit safe mode and uploading datasets (/datasets) ...")
    run_cmd(["docker", "exec", "namenode", "hdfs", "dfsadmin", "-safemode", "wait"])
    run_cmd(["docker", "exec", "namenode", "hdfs", "dfs", "-mkdir", "-p", "/datasets"])
    block_bytes = split_mb * 1024 * 1024
    for size_mb in sizes:
        fname = "text_{}mb.txt".format(size_mb)
        local_bytes = (DATA_DIR / fname).stat().st_size
        hdfs_path = "/datasets/{}".format(fname)
        check = run_cmd(
            ["docker", "exec", "namenode", "hdfs", "dfs", "-stat", "%b %o", hdfs_path],
            check=False,
        )
        if check.returncode == 0:
            stat_lines = [ln.strip() for ln in check.stdout.splitlines() if re.match(r"^\d+\s+\d+$", ln.strip())]
            if stat_lines:
                hdfs_bytes, hdfs_block = map(int, stat_lines[-1].split())
                if hdfs_bytes == local_bytes and hdfs_block == block_bytes:
                    print(
                        "  - {} already in HDFS ({:.2f} MB, {} MB blocks)".format(
                            hdfs_path, local_bytes / 1048576.0, split_mb
                        )
                    )
                    continue
        print(
            "  - Uploading {} ({:.2f} MB) to HDFS with {} MB block size ...".format(
                fname, local_bytes / 1048576.0, split_mb
            )
        )
        t0 = time.perf_counter()
        run_cmd(
            [
                "docker",
                "exec",
                "namenode",
                "hdfs",
                "dfs",
                "-D",
                "dfs.blocksize={}".format(block_bytes),
                "-put",
                "-f",
                "/data/" + fname,
                hdfs_path,
            ]
        )
        print("    Uploaded in {:.2f}s".format(time.perf_counter() - t0))


def get_running_nodemanagers():
    res = run_cmd(["docker", "exec", "resourcemanager", "yarn", "node", "-list"], check=False)
    if res.returncode != 0:
        return -1
    count = 0
    for line in res.stdout.splitlines():
        if re.search(r"\bRUNNING\b", line):
            count += 1
    return count


def set_worker_count(target_workers, timeout_sec=120):
    active = ALL_WORKERS[:target_workers]
    inactive = ALL_WORKERS[target_workers:]
    print("\n--- Scaling YARN cluster to {} worker(s): {} ---".format(target_workers, ", ".join(active)))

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


def run_standalone(size_mb, run_idx):
    fname = "/data/text_{}mb.txt".format(size_mb)
    t0 = time.perf_counter()
    res = run_cmd(
        ["docker", "exec", "namenode", "python3", "/code/standalone_wordcount.py", fname],
        check=True,
    )
    wall_sec = time.perf_counter() - t0

    internal_sec = wall_sec
    unique_words = 0
    total_words = 0
    for line in res.stdout.splitlines():
        if line.startswith("ELAPSED_SEC="):
            internal_sec = float(line.split("=", 1)[1])
        elif line.startswith("UNIQUE_WORDS="):
            unique_words = int(line.split("=", 1)[1])
        elif line.startswith("TOTAL_WORDS="):
            total_words = int(line.split("=", 1)[1])

    print(
        "  [Standalone] {} MB | run {} | time={:.2f}s | words={} (unique={})".format(
            size_mb, run_idx, internal_sec, total_words, unique_words
        )
    )
    return {
        "mode": "standalone",
        "workers": 0,
        "size_mb": size_mb,
        "run": run_idx,
        "elapsed_sec": round(internal_sec, 3),
        "map_tasks": 0,
        "reduce_tasks": 0,
        "cpu_time_ms": 0,
        "output_records": unique_words,
    }


def parse_counter(output, pattern):
    m = re.search(pattern, output)
    return int(m.group(1)) if m else 0


def run_hadoop_job(size_mb, workers, run_idx, split_mb, reduces):
    hdfs_input = "/datasets/text_{}mb.txt".format(size_mb)
    hdfs_output = "/benchmarks/out_{}mb_{}w_r{}".format(size_mb, workers, run_idx)
    split_bytes = split_mb * 1024 * 1024

    run_cmd(["docker", "exec", "namenode", "hdfs", "dfs", "-rm", "-r", "-f", hdfs_output], check=False)

    hadoop_cmd = (
        "hadoop jar {jar} "
        "-D mapreduce.input.fileinputformat.split.maxsize={split_bytes} "
        "-D mapreduce.job.reduces={reduces} "
        "-files /code/mapper.py,/code/reducer.py "
        "-mapper 'python3 mapper.py' "
        "-combiner 'python3 reducer.py' "
        "-reducer 'python3 reducer.py' "
        "-input {inp} -output {out}"
    ).format(
        jar=STREAMING_JAR,
        split_bytes=split_bytes,
        reduces=reduces,
        inp=hdfs_input,
        out=hdfs_output,
    )

    t0 = time.perf_counter()
    res = run_cmd(["docker", "exec", "namenode", "sh", "-c", hadoop_cmd], check=True)
    elapsed_sec = time.perf_counter() - t0

    map_tasks = parse_counter(res.stdout, r"Launched map tasks=(\d+)")
    reduce_tasks = parse_counter(res.stdout, r"Launched reduce tasks=(\d+)")
    cpu_time_ms = parse_counter(res.stdout, r"CPU time spent \(ms\)=(\d+)")
    out_records = parse_counter(res.stdout, r"Reduce output records=(\d+)")

    print(
        "  [Hadoop {}w] {} MB | run {} | time={:.2f}s | maps={} reduces={} | unique_words={}".format(
            workers, size_mb, run_idx, elapsed_sec, map_tasks, reduce_tasks, out_records
        )
    )
    return {
        "mode": "hadoop_{}w".format(workers),
        "workers": workers,
        "size_mb": size_mb,
        "run": run_idx,
        "elapsed_sec": round(elapsed_sec, 3),
        "map_tasks": map_tasks,
        "reduce_tasks": reduce_tasks,
        "cpu_time_ms": cpu_time_ms,
        "output_records": out_records,
    }


def save_outputs(rows, sizes, workers_list):
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = RESULTS_DIR / "benchmark_results.csv"
    fieldnames = [
        "mode",
        "workers",
        "size_mb",
        "run",
        "elapsed_sec",
        "map_tasks",
        "reduce_tasks",
        "cpu_time_ms",
        "output_records",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    grouped = defaultdict(list)
    for r in rows:
        grouped[(r["size_mb"], r["mode"])].append(r)

    md_lines = [
        "# CST435 Hadoop MapReduce Performance Benchmark Results",
        "",
        "## Execution Time, Speedup & Efficiency Summary",
        "",
        "| Dataset (MB) | Configuration | Avg Time (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Efficiency (%) | Map Tasks |",
        "|---:|---|---:|---:|---:|---:|---:|---:|",
    ]

    modes_order = ["standalone"] + ["hadoop_{}w".format(w) for w in workers_list]
    for size_mb in sizes:
        h1_runs = grouped.get((size_mb, "hadoop_1w"), [])
        h1_avg = statistics.mean(r["elapsed_sec"] for r in h1_runs) if h1_runs else None

        for mode in modes_order:
            mode_rows = grouped.get((size_mb, mode), [])
            if not mode_rows:
                continue
            times = [r["elapsed_sec"] for r in mode_rows]
            avg_t = statistics.mean(times)
            std_t = statistics.stdev(times) if len(times) > 1 else 0.0
            throughput = size_mb / avg_t if avg_t > 0 else 0.0
            maps = mode_rows[0]["map_tasks"]

            if mode == "standalone":
                label = "Standalone Python (1 container)"
                speedup_str = "-"
                eff_str = "-"
                maps_str = "-"
            else:
                w = mode_rows[0]["workers"]
                label = "Hadoop YARN ({} NodeManager{})".format(w, "" if w == 1 else "s")
                if h1_avg and avg_t > 0:
                    sp = h1_avg / avg_t
                    eff = (sp / w) * 100.0
                    speedup_str = "{:.2f}x".format(sp)
                    eff_str = "{:.1f}%".format(eff)
                else:
                    speedup_str = "-"
                    eff_str = "-"
                maps_str = str(maps)

            md_lines.append(
                "| {} | {} | {:.2f} | {:.2f} | {:.2f} | {} | {} | {} |".format(
                    size_mb, label, avg_t, std_t, throughput, speedup_str, eff_str, maps_str
                )
            )

    md_text = "\n".join(md_lines) + "\n"
    md_path = RESULTS_DIR / "benchmark_summary.md"
    md_path.write_text(md_text, encoding="utf-8")

    print("\n" + "=" * 72)
    print(md_text)
    print("Saved raw CSV:      {}".format(csv_path))
    print("Saved Markdown:     {}".format(md_path))


def main():
    parser = argparse.ArgumentParser(description="Run CST435 Hadoop single vs multi-container benchmarks.")
    parser.add_argument("--sizes", nargs="+", type=int, default=[50, 200, 500], help="Dataset sizes in MB")
    parser.add_argument("--workers", nargs="+", type=int, default=[1, 2, 4], help="Worker counts (1-4)")
    parser.add_argument("--runs", type=int, default=3, help="Number of trials per configuration")
    parser.add_argument("--split-mb", type=int, default=16, help="Max input split size in MB (default: 16)")
    parser.add_argument("--reduces", type=int, default=2, help="Number of reduce tasks (default: 2)")
    parser.add_argument("--skip-standalone", action="store_true", help="Skip standalone Python baseline")
    parser.add_argument("--skip-hadoop", action="store_true", help="Skip Hadoop YARN benchmarks")
    parser.add_argument(
        "--quick",
        action="store_true",
        help="Quick verification run (50 MB, 1/2/4 workers, 1 run each)",
    )
    args = parser.parse_args()

    if args.quick:
        args.sizes = [50]
        args.workers = [1, 2, 4]
        args.runs = 1

    for w in args.workers:
        if w < 1 or w > len(ALL_WORKERS):
            raise ValueError("Worker count must be between 1 and {}".format(len(ALL_WORKERS)))

    ensure_datasets(args.sizes)
    if not args.skip_hadoop:
        ensure_hdfs_datasets(args.sizes, args.split_mb)

    rows = []

    if not args.skip_standalone:
        print("\n[3/4] Running standalone Python baseline inside namenode container ...")
        for size_mb in args.sizes:
            for run_idx in range(1, args.runs + 1):
                rows.append(run_standalone(size_mb, run_idx))

    if not args.skip_hadoop:
        print("\n[4/4] Running Hadoop YARN Streaming benchmarks ...")
        for w in args.workers:
            set_worker_count(w)
            for size_mb in args.sizes:
                for run_idx in range(1, args.runs + 1):
                    rows.append(run_hadoop_job(size_mb, w, run_idx, args.split_mb, args.reduces))

    save_outputs(rows, args.sizes, args.workers)


if __name__ == "__main__":
    main()
