# CST435 Benchmark Statistical Analysis

Metrics use **median** execution time across trials (robust to cold-cache / GC spikes) alongside sample **standard deviation**. Runs deviating more than **20%** from their group median are flagged as outliers.

## Performance, Speedup & Efficiency Summary

| Dataset (MB) | Configuration | Runs | Median (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Parallel Efficiency | Speedup vs Standalone | Map / Reduce | Outliers | Verified |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 10 | Standalone Python | 5 | 0.82 | 0.00 | 12.14 | - | - | 1.00x | - | none | baseline |
| 10 | Hadoop (1 Worker) | 5 | 17.95 | 10.91 | 0.56 | 1.00x | 100.0% | 0.05x | 2 / 1 | run 1 | pass (5/5) |
| 10 | Hadoop (2 Workers) | 5 | 17.00 | 8.98 | 0.59 | 1.06x | 52.8% | 0.05x | 2 / 2 | run 1 | pass (5/5) |
| 10 | Hadoop (4 Workers) | 5 | 17.00 | 10.71 | 0.59 | 1.06x | 26.4% | 0.05x | 2 / 4 | run 1 | pass (5/5) |
| 500 | Standalone Python | 5 | 36.48 | 0.09 | 13.71 | - | - | 1.00x | - | none | baseline |
| 500 | Hadoop (1 Worker) | 5 | 82.74 | 0.86 | 6.04 | 1.00x | 100.0% | 0.44x | 16 / 1 | none | pass (5/5) |
| 500 | Hadoop (2 Workers) | 5 | 53.11 | 0.12 | 9.41 | 1.56x | 77.9% | 0.69x | 16 / 2 | none | pass (5/5) |
| 500 | Hadoop (4 Workers) | 5 | 43.19 | 0.44 | 11.58 | 1.92x | 47.9% | 0.84x | 16 / 4 | none | pass (5/5) |
| 1024 | Standalone Python | 5 | 76.14 | 0.84 | 13.45 | - | - | 1.00x | - | none | baseline |
| 1024 | Hadoop (1 Worker) | 5 | 151.07 | 0.94 | 6.78 | 1.00x | 100.0% | 0.50x | 32 / 1 | none | pass (5/5) |
| 1024 | Hadoop (2 Workers) | 5 | 87.36 | 0.85 | 11.72 | 1.73x | 86.5% | 0.87x | 32 / 2 | none | pass (5/5) |
| 1024 | Hadoop (4 Workers) | 5 | 67.48 | 1.38 | 15.18 | 2.24x | 56.0% | 1.13x | 32 / 4 | none | pass (5/5) |
| 2048 | Standalone Python | 5 | 153.16 | 1.13 | 13.37 | - | - | 1.00x | - | none | baseline |
| 2048 | Hadoop (1 Worker) | 5 | 289.09 | 1.52 | 7.08 | 1.00x | 100.0% | 0.53x | 64 / 1 | none | pass (5/5) |
| 2048 | Hadoop (2 Workers) | 5 | 156.02 | 1.49 | 13.13 | 1.85x | 92.6% | 0.98x | 64 / 2 | none | pass (5/5) |
| 2048 | Hadoop (4 Workers) | 5 | 114.49 | 2.80 | 17.89 | 2.53x | 63.1% | 1.34x | 64 / 4 | none | pass (5/5) |
| 4096 | Standalone Python | 5 | 306.51 | 1.40 | 13.36 | - | - | 1.00x | - | none | baseline |
| 4096 | Hadoop (1 Worker) | 5 | 557.09 | 4.23 | 7.35 | 1.00x | 100.0% | 0.55x | 128 / 1 | none | pass (5/5) |
| 4096 | Hadoop (2 Workers) | 5 | 293.81 | 1.85 | 13.94 | 1.90x | 94.8% | 1.04x | 128 / 2 | none | pass (5/5) |
| 4096 | Hadoop (4 Workers) | 5 | 210.79 | 2.34 | 19.43 | 2.64x | 66.1% | 1.45x | 128 / 4 | none | pass (5/5) |

## Flagged Outliers (>20% Deviation from Median)

| Dataset (MB) | Mode | Run | Elapsed (s) | Group Median (s) | Deviation (%) |
|---:|---|---:|---:|---:|---:|
| 10 | hadoop_1w | 1 | 41.84 | 17.95 | +133.0% |
| 10 | hadoop_2w | 1 | 37.08 | 17.00 | +118.0% |
| 10 | hadoop_4w | 1 | 40.93 | 17.00 | +140.8% |

## Hadoop MapReduce Counter Averages

| Dataset (MB) | Configuration | Map Tasks | Reduce Tasks | Map Output Records | Shuffle (MB) | Avg CPU Time (s) | Unique Keys |
|---:|---|---:|---:|---:|---:|---:|---:|
| 10 | Hadoop (1 Worker) | 2 | 1 | 8,920 | 0.14 | 1.64 | 4,460 |
| 10 | Hadoop (2 Workers) | 2 | 2 | 8,920 | 0.14 | 2.32 | 4,460 |
| 10 | Hadoop (4 Workers) | 2 | 4 | 8,920 | 0.14 | 3.56 | 4,460 |
| 500 | Hadoop (1 Worker) | 16 | 1 | 70,464 | 1.14 | 13.77 | 4,404 |
| 500 | Hadoop (2 Workers) | 16 | 2 | 70,464 | 1.14 | 15.63 | 4,404 |
| 500 | Hadoop (4 Workers) | 16 | 4 | 70,464 | 1.14 | 108.73 | 4,404 |
| 1024 | Hadoop (1 Worker) | 32 | 1 | 140,928 | 2.28 | 26.84 | 4,404 |
| 1024 | Hadoop (2 Workers) | 32 | 2 | 140,928 | 2.28 | 30.22 | 4,404 |
| 1024 | Hadoop (4 Workers) | 32 | 4 | 140,928 | 2.28 | 233.16 | 4,404 |
| 2048 | Hadoop (1 Worker) | 64 | 1 | 281,856 | 4.56 | 53.17 | 4,404 |
| 2048 | Hadoop (2 Workers) | 64 | 2 | 281,856 | 4.56 | 58.49 | 4,404 |
| 2048 | Hadoop (4 Workers) | 64 | 4 | 281,856 | 4.56 | 511.02 | 4,404 |
| 4096 | Hadoop (1 Worker) | 128 | 1 | 563,712 | 9.11 | 106.21 | 4,404 |
| 4096 | Hadoop (2 Workers) | 128 | 2 | 563,712 | 9.11 | 115.32 | 4,404 |
| 4096 | Hadoop (4 Workers) | 128 | 4 | 563,712 | 9.11 | 1017.00 | 4,404 |
