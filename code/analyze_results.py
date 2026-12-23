#!/usr/bin/env python3
"""
Post-processing analysis script for CST435 Hadoop benchmark CSV files.

Computes per-(dataset, configuration) statistics:
  - Median and sample standard deviation of elapsed execution time
  - Outlier detection: flags any individual run deviating >20% from its group median
  - Parallel speedup vs. 1 Hadoop worker (T_1w / T_pw using medians)
  - Parallel efficiency (Speedup / Workers * 100%)
  - Speedup vs. Standalone baseline (T_standalone / T_hadoop using medians)
  - Verification summary and MapReduce counter averages

Writes analysis_summary.md and analysis_summary.csv to --output-dir.
"""
import argparse
import csv
import statistics
from collections import defaultdict
from pathlib import Path


def load_rows(input_paths):
    """Load one or more benchmark CSV files into a list of typed dicts."""
    rows = []
    for path in input_paths:
        with open(path, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for r in reader:
                mode = r["mode"].strip()
                mapper = (r.get("mapper") or "").strip() or (
                    "standalone" if mode == "standalone" else "inmapper"
                )
                rows.append(
                    {
                        "source_file": Path(path).name,
                        "mode": mode,
                        "mapper": mapper,
                        "workers": int(r["workers"]),
                        "size_mb": int(r["size_mb"]),
                        "run": int(r["run"]),
                        "elapsed_sec": float(r["elapsed_sec"]),
                        "map_tasks": int(r.get("map_tasks") or 0),
                        "reduce_tasks": int(r.get("reduce_tasks") or 0),
                        "map_output_records": int(r.get("map_output_records") or 0),
                        "reduce_shuffle_bytes": int(r.get("reduce_shuffle_bytes") or 0),
                        "cpu_time_ms": int(r.get("cpu_time_ms") or 0),
                        "output_records": int(r.get("output_records") or 0),
                        "verified": (r.get("verified") or "").strip(),
                    }
                )
    return rows


def analyze(rows, outlier_threshold=0.20):
    """Compute grouped median/std/speedup/efficiency and flag outliers."""
    grouped = defaultdict(list)
    for r in rows:
        grouped[(r["size_mb"], r["mode"], r["mapper"], r["workers"])].append(r)

    # First pass: compute median, std dev, and outliers for every group
    group_stats = {}
    flagged_outliers = []

    for key, group_rows in grouped.items():
        size_mb, mode, mapper, workers = key
        times = [r["elapsed_sec"] for r in group_rows]
        med = statistics.median(times)
        mean = statistics.mean(times)
        std = statistics.stdev(times) if len(times) > 1 else 0.0

        group_outlier_runs = []
        for r in sorted(group_rows, key=lambda x: x["run"]):
            if med > 0:
                dev = (r["elapsed_sec"] - med) / med
                if abs(dev) > outlier_threshold:
                    group_outlier_runs.append(r["run"])
                    flagged_outliers.append(
                        {
                            "size_mb": size_mb,
                            "mode": mode,
                            "mapper": mapper,
                            "workers": workers,
                            "run": r["run"],
                            "elapsed_sec": r["elapsed_sec"],
                            "median_sec": med,
                            "deviation_pct": dev * 100.0,
                        }
                    )

        ver_values = [r["verified"] for r in group_rows]
        if mode == "standalone":
            ver_summary = "baseline"
        else:
            passes = sum(1 for v in ver_values if v == "pass")
            fails = sum(1 for v in ver_values if v == "fail")
            if fails > 0:
                ver_summary = "FAIL ({}/{} pass)".format(passes, len(ver_values))
            elif passes == len(ver_values):
                ver_summary = "pass ({}/{})".format(passes, len(ver_values))
            else:
                ver_summary = "{}/{} pass".format(passes, len(ver_values))

        group_stats[key] = {
            "size_mb": size_mb,
            "mode": mode,
            "mapper": mapper,
            "workers": workers,
            "runs": len(group_rows),
            "median_sec": med,
            "mean_sec": mean,
            "std_sec": std,
            "min_sec": min(times),
            "max_sec": max(times),
            "throughput_mb_s": size_mb / med if med > 0 else 0.0,
            "map_tasks": group_rows[0]["map_tasks"],
            "reduce_tasks": group_rows[0]["reduce_tasks"],
            "avg_map_out": statistics.mean(r["map_output_records"] for r in group_rows),
            "avg_shuffle_mb": statistics.mean(r["reduce_shuffle_bytes"] for r in group_rows) / 1048576.0,
            "avg_cpu_sec": statistics.mean(r["cpu_time_ms"] for r in group_rows) / 1000.0,
            "unique_words": group_rows[0]["output_records"],
            "outlier_runs": group_outlier_runs,
            "verified": ver_summary,
        }

    # Build lookup tables for 1-worker Hadoop baseline and standalone baseline
    standalone_med = {}
    hadoop_1w_med = {}
    for key, st in group_stats.items():
        size_mb, mode, mapper, workers = key
        if mode == "standalone":
            standalone_med[size_mb] = st["median_sec"]
        elif workers == 1:
            hadoop_1w_med[(size_mb, mapper)] = st["median_sec"]

    # Second pass: compute speedup, parallel efficiency, and speedup vs standalone
    summary_rows = []
    ordered_keys = sorted(
        group_stats.keys(),
        key=lambda k: (k[0], 0 if k[1] == "standalone" else 1, k[2], k[3]),
    )
    for key in ordered_keys:
        st = group_stats[key]
        size_mb, mode, mapper, workers = key
        med = st["median_sec"]

        if mode == "standalone":
            st["speedup_vs_1w"] = None
            st["efficiency_pct"] = None
            st["speedup_vs_standalone"] = 1.0
        else:
            base_1w = hadoop_1w_med.get((size_mb, mapper))
            if base_1w and med > 0:
                sp = base_1w / med
                st["speedup_vs_1w"] = sp
                st["efficiency_pct"] = (sp / workers) * 100.0
            else:
                st["speedup_vs_1w"] = None
                st["efficiency_pct"] = None

            base_sa = standalone_med.get(size_mb)
            st["speedup_vs_standalone"] = (base_sa / med) if (base_sa and med > 0) else None

        summary_rows.append(st)

    return summary_rows, flagged_outliers


def format_label(st, multiple_mappers):
    if st["mode"] == "standalone":
        return "Standalone Python"
    unit = "Worker" if st["workers"] == 1 else "Workers"
    if multiple_mappers:
        return "Hadoop [{}] ({} {})".format(st["mapper"], st["workers"], unit)
    return "Hadoop ({} {})".format(st["workers"], unit)


def write_reports(summary_rows, flagged_outliers, output_dir, prefix="analysis", outlier_pct=20):
    """Write Markdown and CSV analysis reports into output_dir."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    mappers = {st["mapper"] for st in summary_rows if st["workers"] > 0}
    multiple_mappers = len(mappers) > 1

    # 1. Write summary CSV
    csv_path = output_dir / "{}_summary.csv".format(prefix)
    csv_fields = [
        "size_mb",
        "mode",
        "mapper",
        "workers",
        "runs",
        "median_sec",
        "mean_sec",
        "std_sec",
        "min_sec",
        "max_sec",
        "throughput_mb_s",
        "speedup_vs_1w",
        "efficiency_pct",
        "speedup_vs_standalone",
        "map_tasks",
        "reduce_tasks",
        "outlier_runs",
        "verified",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=csv_fields)
        writer.writeheader()
        for st in summary_rows:
            writer.writerow(
                {
                    "size_mb": st["size_mb"],
                    "mode": st["mode"],
                    "mapper": st["mapper"],
                    "workers": st["workers"],
                    "runs": st["runs"],
                    "median_sec": round(st["median_sec"], 3),
                    "mean_sec": round(st["mean_sec"], 3),
                    "std_sec": round(st["std_sec"], 3),
                    "min_sec": round(st["min_sec"], 3),
                    "max_sec": round(st["max_sec"], 3),
                    "throughput_mb_s": round(st["throughput_mb_s"], 3),
                    "speedup_vs_1w": round(st["speedup_vs_1w"], 3) if st["speedup_vs_1w"] is not None else "",
                    "efficiency_pct": round(st["efficiency_pct"], 2) if st["efficiency_pct"] is not None else "",
                    "speedup_vs_standalone": (
                        round(st["speedup_vs_standalone"], 3) if st["speedup_vs_standalone"] is not None else ""
                    ),
                    "map_tasks": st["map_tasks"],
                    "reduce_tasks": st["reduce_tasks"],
                    "outlier_runs": ";".join("r{}".format(x) for x in st["outlier_runs"]),
                    "verified": st["verified"],
                }
            )

    # 2. Write Markdown report
    md_lines = [
        "# CST435 Benchmark Statistical Analysis",
        "",
        "Metrics use **median** execution time across trials (robust to cold-cache / GC spikes) alongside sample **standard deviation**. Runs deviating more than **{}%** from their group median are flagged as outliers.".format(
            outlier_pct
        ),
        "",
        "## Performance, Speedup & Efficiency Summary",
        "",
        "| Dataset (MB) | Configuration | Runs | Median (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Parallel Efficiency | Speedup vs Standalone | Map / Reduce | Outliers | Verified |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|",
    ]

    for st in summary_rows:
        sp_1w = "{:.2f}x".format(st["speedup_vs_1w"]) if st["speedup_vs_1w"] is not None else "-"
        eff = "{:.1f}%".format(st["efficiency_pct"]) if st["efficiency_pct"] is not None else "-"
        sp_sa = (
            "{:.2f}x".format(st["speedup_vs_standalone"]) if st["speedup_vs_standalone"] is not None else "-"
        )
        tasks = "-" if st["mode"] == "standalone" else "{} / {}".format(st["map_tasks"], st["reduce_tasks"])
        out_str = (
            ", ".join("run {}".format(r) for r in st["outlier_runs"]) if st["outlier_runs"] else "none"
        )
        md_lines.append(
            "| {} | {} | {} | {:.2f} | {:.2f} | {:.2f} | {} | {} | {} | {} | {} | {} |".format(
                st["size_mb"],
                format_label(st, multiple_mappers),
                st["runs"],
                st["median_sec"],
                st["std_sec"],
                st["throughput_mb_s"],
                sp_1w,
                eff,
                sp_sa,
                tasks,
                out_str,
                st["verified"],
            )
        )

    md_lines.extend(["", "## Flagged Outliers (>{}% Deviation from Median)".format(outlier_pct), ""])
    if flagged_outliers:
        md_lines.extend(
            [
                "| Dataset (MB) | Mode | Run | Elapsed (s) | Group Median (s) | Deviation (%) |",
                "|---:|---|---:|---:|---:|---:|",
            ]
        )
        for o in sorted(flagged_outliers, key=lambda x: (x["size_mb"], x["mode"], x["run"])):
            md_lines.append(
                "| {} | {} | {} | {:.2f} | {:.2f} | {:+.1f}% |".format(
                    o["size_mb"], o["mode"], o["run"], o["elapsed_sec"], o["median_sec"], o["deviation_pct"]
                )
            )
    else:
        md_lines.append("No runs deviated by more than {}% from their group median.".format(outlier_pct))

    # Hadoop counter averages section
    hadoop_rows = [st for st in summary_rows if st["workers"] > 0]
    if hadoop_rows:
        md_lines.extend(
            [
                "",
                "## Hadoop MapReduce Counter Averages",
                "",
                "| Dataset (MB) | Configuration | Map Tasks | Reduce Tasks | Map Output Records | Shuffle (MB) | Avg CPU Time (s) | Unique Keys |",
                "|---:|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for st in hadoop_rows:
            md_lines.append(
                "| {} | {} | {} | {} | {:,.0f} | {:.2f} | {:.2f} | {:,} |".format(
                    st["size_mb"],
                    format_label(st, multiple_mappers),
                    st["map_tasks"],
                    st["reduce_tasks"],
                    st["avg_map_out"],
                    st["avg_shuffle_mb"],
                    st["avg_cpu_sec"],
                    st["unique_words"],
                )
            )

    md_path = output_dir / "{}_summary.md".format(prefix)
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return md_path, csv_path


def main():
    parser = argparse.ArgumentParser(description="Analyze CST435 Hadoop benchmark CSV results.")
    parser.add_argument(
        "--input",
        nargs="+",
        required=True,
        help="One or more benchmark CSV files to analyze",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Output directory for analysis_summary.md and .csv (default: parent dir of first input CSV)",
    )
    parser.add_argument(
        "--prefix",
        default="analysis",
        help="Filename prefix for output files (default: analysis)",
    )
    parser.add_argument(
        "--outlier-pct",
        type=float,
        default=20.0,
        help="Percentage deviation from median above which a run is flagged as an outlier (default: 20)",
    )
    args = parser.parse_args()

    input_paths = [Path(p) for p in args.input]
    for p in input_paths:
        if not p.exists():
            raise FileNotFoundError("Benchmark CSV not found: {}".format(p))

    output_dir = Path(args.output_dir) if args.output_dir else input_paths[0].parent
    rows = load_rows(input_paths)
    if not rows:
        raise ValueError("No benchmark rows found in input CSV file(s).")

    summary_rows, flagged_outliers = analyze(rows, outlier_threshold=args.outlier_pct / 100.0)
    md_path, csv_path = write_reports(
        summary_rows, flagged_outliers, output_dir, prefix=args.prefix, outlier_pct=int(args.outlier_pct)
    )

    print(md_path.read_text(encoding="utf-8"))
    print("Saved analysis Markdown: {}".format(md_path))
    print("Saved analysis CSV:      {}".format(csv_path))


if __name__ == "__main__":
    main()
