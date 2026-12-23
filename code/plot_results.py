#!/usr/bin/env python3
"""
Generate publication-ready 300-DPI PNG charts from CST435 Hadoop benchmark CSVs.

Charts produced in --output-dir (using median execution times & sample std dev):
  1. execution_time_vs_workers.png — Time vs. workers per dataset size (with standalone baseline)
  2. speedup.png                   — Parallel speedup (T1 / Tp) vs. ideal linear scaling
  3. efficiency.png                — Parallel efficiency (Speedup / Workers * 100%)
  4. speedup_vs_standalone.png     — Hadoop speedup relative to Standalone (1.0x crossover line)
  5. throughput.png                — Data processing throughput (MB/s) comparison
"""
import argparse
import csv
import math
import statistics
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Clean colorblind-friendly palette suitable for print/PDF 10-page reports
PALETTE = ["#1d4ed8", "#047857", "#d97706", "#7c3aed", "#dc2626", "#0891b2"]
MARKERS = ["o", "s", "^", "D", "v", "P"]


def load_rows(input_paths):
    """Load one or more benchmark CSV files."""
    rows = []
    for p in input_paths:
        with open(p, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for r in reader:
                mode = r["mode"].strip()
                mapper = (r.get("mapper") or "").strip()
                if not mapper:
                    if mode == "standalone":
                        mapper = "standalone"
                    elif "naive" in mode:
                        mapper = "naive"
                    else:
                        mapper = "inmapper"
                rows.append(
                    {
                        "mode": mode,
                        "mapper": mapper,
                        "workers": int(r["workers"]),
                        "size_mb": int(r["size_mb"]),
                        "run": int(r["run"]),
                        "elapsed_sec": float(r["elapsed_sec"]),
                    }
                )
    return rows


def aggregate(rows):
    """Aggregate trials by (size_mb, mode, mapper, workers) using median and std dev."""
    grouped = defaultdict(list)
    for r in rows:
        grouped[(r["size_mb"], r["mode"], r["mapper"], r["workers"])].append(r["elapsed_sec"])

    summary = []
    for (size_mb, mode, mapper, workers), times in grouped.items():
        med_t = statistics.median(times)
        std_t = statistics.stdev(times) if len(times) > 1 else 0.0
        summary.append(
            {
                "size_mb": size_mb,
                "mode": mode,
                "mapper": mapper,
                "workers": workers,
                "median_sec": med_t,
                "std_sec": std_t,
                "throughput": size_mb / med_t if med_t > 0 else 0.0,
            }
        )
    return summary


def format_size_label(size_mb):
    if size_mb >= 1024 and size_mb % 1024 == 0:
        return "{} GB ({} MB)".format(size_mb // 1024, size_mb)
    return "{} MB".format(size_mb)


def plot_time_vs_workers(summary, sizes, mappers, out_path):
    """
    Create a clean subplot grid: one panel per dataset size showing
    median Hadoop execution time (+/- std dev) vs. worker count, with
    Standalone Python plotted as a horizontal dashed reference line.
    """
    n_sizes = len(sizes)
    ncols = min(3, n_sizes)
    nrows = math.ceil(n_sizes / float(ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(4.8 * ncols, 4.1 * nrows), squeeze=False)
    multiple_mappers = len(mappers) > 1

    all_workers = sorted({s["workers"] for s in summary if s["workers"] > 0})

    for idx, size_mb in enumerate(sizes):
        ax = axes[idx // ncols][idx % ncols]

        # Plot Standalone baseline horizontal line
        sa = next((s for s in summary if s["size_mb"] == size_mb and s["mode"] == "standalone"), None)
        if sa:
            ax.axhline(
                sa["median_sec"],
                linestyle="--",
                color="#dc2626",
                linewidth=1.8,
                label="Standalone ({:.1f}s)".format(sa["median_sec"]),
            )
            if sa["std_sec"] > 0 and all_workers:
                ax.axhspan(
                    max(0.0, sa["median_sec"] - sa["std_sec"]),
                    sa["median_sec"] + sa["std_sec"],
                    color="#dc2626",
                    alpha=0.08,
                )

        # Plot Hadoop worker curves
        for m_idx, mk in enumerate(mappers):
            pts = sorted(
                [s for s in summary if s["size_mb"] == size_mb and s["workers"] > 0 and s["mapper"] == mk],
                key=lambda d: d["workers"],
            )
            if not pts:
                continue
            xs = [p["workers"] for p in pts]
            ys = [p["median_sec"] for p in pts]
            errs = [p["std_sec"] for p in pts]
            label = "Hadoop ({})".format(mk) if multiple_mappers else "Hadoop YARN"
            color = PALETTE[m_idx % len(PALETTE)]
            marker = MARKERS[m_idx % len(MARKERS)]

            ax.errorbar(
                xs,
                ys,
                yerr=errs if any(e > 0 for e in errs) else None,
                marker=marker,
                linewidth=2.2,
                markersize=6.5,
                capsize=4,
                color=color,
                label=label,
            )
            for x, y, err in zip(xs, ys, errs):
                # Place label clearly above the top of the error bar
                y_anchor = y + err if err > 0 else y
                ax.annotate(
                    "{:.1f}s".format(y),
                    (x, y_anchor),
                    textcoords="offset points",
                    xytext=(0, 6),
                    ha="center",
                    fontsize=8.5,
                    fontweight="bold",
                )

        ax.set_title(format_size_label(size_mb), fontsize=11, fontweight="bold")
        ax.set_xlabel("YARN Worker Nodes", fontsize=9.5)
        ax.set_ylabel("Median Time (s)", fontsize=9.5)
        if all_workers:
            ax.set_xticks(all_workers)
            ax.set_xlim(min(all_workers) - 0.35, max(all_workers) + 0.35)
        ax.set_ylim(bottom=0, top=ax.get_ylim()[1] * 1.18)
        ax.grid(True, linestyle="--", alpha=0.45)
        ax.legend(fontsize=8.5, frameon=True, loc="best")

    # Hide unused subplot panels
    for idx in range(n_sizes, nrows * ncols):
        axes[idx // ncols][idx % ncols].axis("off")

    fig.suptitle("Execution Time vs. Worker Count (Median ± Std Dev)", fontsize=13, fontweight="bold", y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def plot_scaling_metric(summary, sizes, mappers, metric, out_path):
    """
    Plot either:
      - metric='speedup': Parallel Speedup (T_1w / T_pw) with Ideal Linear line
      - metric='efficiency': Parallel Efficiency (Speedup / Workers * 100%) with 100% line
      - metric='vs_standalone': Speedup vs. Standalone (T_standalone / T_hadoop) with 1.0x parity line
    """
    all_workers = sorted({s["workers"] for s in summary if s["workers"] > 0})
    if not all_workers:
        return False

    fig, ax = plt.subplots(figsize=(7.6, 4.8))
    multiple_mappers = len(mappers) > 1
    series_idx = 0
    plotted = False

    # Track (x, y, text, color) so labels at the same x can be nudged apart cleanly
    annotations_by_x = defaultdict(list)

    for size_mb in sizes:
        sa = next((s for s in summary if s["size_mb"] == size_mb and s["mode"] == "standalone"), None)
        for mk in mappers:
            pts = sorted(
                [s for s in summary if s["size_mb"] == size_mb and s["workers"] > 0 and s["mapper"] == mk],
                key=lambda d: d["workers"],
            )
            if not pts:
                continue

            xs = [p["workers"] for p in pts]
            if metric in ("speedup", "efficiency"):
                base_1w = next((p["median_sec"] for p in pts if p["workers"] == 1), None)
                if not base_1w:
                    continue
                ys = [base_1w / p["median_sec"] for p in pts]
                if metric == "efficiency":
                    ys = [(sp / w) * 100.0 for sp, w in zip(ys, xs)]
            else:
                if not sa or sa["median_sec"] <= 0:
                    continue
                ys = [sa["median_sec"] / p["median_sec"] for p in pts]

            label = (
                "{} ({})".format(format_size_label(size_mb), mk)
                if multiple_mappers
                else format_size_label(size_mb)
            )
            color = PALETTE[series_idx % len(PALETTE)]
            marker = MARKERS[series_idx % len(MARKERS)]
            series_idx += 1
            plotted = True

            ax.plot(xs, ys, marker=marker, linewidth=2.2, markersize=6.8, color=color, label=label)
            for x, y in zip(xs, ys):
                # Avoid stacking identical 1.00x / 100.0% labels at x=1
                if metric in ("speedup", "efficiency") and x == 1 and series_idx > 1:
                    continue
                txt = "{:.1f}%".format(y) if metric == "efficiency" else "{:.2f}x".format(y)
                annotations_by_x[x].append((y, txt, color))

    if not plotted:
        plt.close(fig)
        return False

    if metric == "speedup":
        ax.plot(all_workers, all_workers, linestyle="--", color="#6b7280", linewidth=1.6, label="Ideal Linear")
        ax.set_title("Parallel Speedup vs. 1 Worker", fontsize=12.5, fontweight="bold", pad=10)
        ax.set_ylabel("Speedup (T₁ / Tₚ)", fontsize=10.5)
        ax.set_ylim(bottom=0, top=max(max(all_workers), ax.get_ylim()[1]) * 1.15)
    elif metric == "efficiency":
        ax.axhline(100.0, linestyle="--", color="#6b7280", linewidth=1.6, label="Ideal (100%)")
        ax.set_title("Parallel Efficiency vs. Worker Count", fontsize=12.5, fontweight="bold", pad=10)
        ax.set_ylabel("Parallel Efficiency (%)", fontsize=10.5)
        ax.set_ylim(bottom=0, top=max(115.0, ax.get_ylim()[1] * 1.12))
    else:
        ax.axhline(1.0, linestyle="--", color="#dc2626", linewidth=1.6, label="Standalone Parity (1.0x)")
        ax.set_title("Hadoop Speedup Relative to Standalone Baseline", fontsize=12.5, fontweight="bold", pad=10)
        ax.set_ylabel("Speedup vs. Standalone (T_standalone / T_hadoop)", fontsize=10.5)
        ax.set_ylim(bottom=0, top=max(1.25, ax.get_ylim()[1] * 1.18))

    # Place non-overlapping value annotations at each worker count
    ymin, ymax = ax.get_ylim()
    min_gap = (ymax - ymin) * 0.055
    for x, items in annotations_by_x.items():
        items.sort(key=lambda t: t[0])
        placed_ys = []
        for y, txt, color in items:
            target_y = y + (ymax - ymin) * 0.025
            for py in placed_ys:
                if abs(target_y - py) < min_gap:
                    target_y = py + min_gap
            placed_ys.append(target_y)
            ax.text(
                x,
                target_y,
                txt,
                ha="center",
                va="bottom",
                fontsize=8.3,
                fontweight="bold",
                color=color,
            )

    ax.set_xlabel("YARN Worker Nodes", fontsize=10.5)
    ax.set_xticks(all_workers)
    ax.grid(True, linestyle="--", alpha=0.45)
    ax.legend(frameon=True, fontsize=9)

    fig.tight_layout()
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    return True


def plot_throughput(summary, sizes, configs, multiple_mappers, out_path):
    """Grouped bar chart of median throughput (MB/s) across configurations and dataset sizes."""
    fig, ax = plt.subplots(figsize=(max(7.5, 1.55 * len(configs) + 1.5), 4.8))
    n_sizes = len(sizes)
    bar_width = 0.72 / max(n_sizes, 1)
    x_positions = list(range(len(configs)))
    lookup = {(s["size_mb"], s["mode"]): s for s in summary}

    for i, size_mb in enumerate(sizes):
        offsets = [x + (i - (n_sizes - 1) / 2.0) * bar_width for x in x_positions]
        vals = [lookup[(size_mb, m)]["throughput"] if (size_mb, m) in lookup else 0.0 for m, _, _ in configs]
        bars = ax.bar(
            offsets,
            vals,
            width=bar_width * 0.92,
            label=format_size_label(size_mb),
            color=PALETTE[i % len(PALETTE)],
            edgecolor="#1f2937",
            linewidth=0.6,
        )
        for bar, val in zip(bars, vals):
            if val > 0:
                ax.annotate(
                    "{:.2f}".format(val),
                    xy=(bar.get_x() + bar.get_width() / 2.0, bar.get_height()),
                    xytext=(0, 4),
                    textcoords="offset points",
                    ha="center",
                    va="bottom",
                    fontsize=8,
                    fontweight="bold",
                )

    def cfg_label(mode, mk, w):
        if mode == "standalone":
            return "Standalone"
        return "Hadoop {}\n({}W)".format(mk, w) if multiple_mappers else "Hadoop {}W".format(w)

    ax.set_xticks(x_positions)
    ax.set_xticklabels([cfg_label(m, mk, w) for m, mk, w in configs], fontsize=9.5)
    ax.set_ylabel("Throughput (MB / second)", fontsize=10.5)
    ax.set_title("Processing Throughput: Standalone vs. Hadoop YARN", fontsize=12, fontweight="bold", pad=12)
    ax.grid(axis="y", linestyle="--", alpha=0.45)
    ax.set_axisbelow(True)
    ax.legend(title="Dataset Size", frameon=True, fontsize=8.5)
    ax.set_ylim(bottom=0, top=ax.get_ylim()[1] * 1.16)

    fig.tight_layout()
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Plot CST435 Hadoop benchmark CSV results.")
    parser.add_argument(
        "--input",
        nargs="+",
        default=["results/v2/benchmark_results.csv"],
        help="One or more benchmark CSV files to plot",
    )
    parser.add_argument(
        "--output-dir",
        default="results/v2/charts",
        help="Output directory for PNG charts",
    )
    args = parser.parse_args()

    input_paths = [Path(p) for p in args.input]
    for p in input_paths:
        if not p.exists():
            raise FileNotFoundError("Benchmark CSV not found: {}".format(p))

    rows = load_rows(input_paths)
    if not rows:
        raise ValueError("No benchmark rows found in input CSV file(s).")

    summary = aggregate(rows)
    sizes = sorted({s["size_mb"] for s in summary})
    mappers = sorted({s["mapper"] for s in summary if s["workers"] > 0})
    multiple_mappers = len(mappers) > 1

    config_set = {(s["mode"], s["mapper"], s["workers"]) for s in summary}
    configs = sorted(config_set, key=lambda c: (0 if c[0] == "standalone" else 1, c[1], c[2]))

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    generated = []

    time_png = out_dir / "execution_time_vs_workers.png"
    plot_time_vs_workers(summary, sizes, mappers, time_png)
    generated.append(time_png)

    sp_png = out_dir / "speedup.png"
    if plot_scaling_metric(summary, sizes, mappers, "speedup", sp_png):
        generated.append(sp_png)

    eff_png = out_dir / "efficiency.png"
    if plot_scaling_metric(summary, sizes, mappers, "efficiency", eff_png):
        generated.append(eff_png)

    sa_png = out_dir / "speedup_vs_standalone.png"
    if plot_scaling_metric(summary, sizes, mappers, "vs_standalone", sa_png):
        generated.append(sa_png)

    tp_png = out_dir / "throughput.png"
    plot_throughput(summary, sizes, configs, multiple_mappers, tp_png)
    generated.append(tp_png)

    print("Saved charts:")
    for g in generated:
        print("  - {}".format(g))


if __name__ == "__main__":
    main()
