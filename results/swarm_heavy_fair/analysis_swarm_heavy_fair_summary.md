# CST435 Benchmark Statistical Analysis

Metrics use **median** execution time across trials (robust to cold-cache / GC spikes) alongside sample **standard deviation**. Runs deviating more than **20%** from their group median are flagged as outliers.

## Performance, Speedup & Efficiency Summary

| Dataset (MB) | Configuration | Runs | Median (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Parallel Efficiency | Speedup vs Standalone | Map / Reduce | Outliers | Verified |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 10 | Standalone Python | 3 | 0.82 | 0.00 | 12.14 | - | - | 1.00x | - | none | baseline |
| 10 | Hadoop (1 Worker) | 3 | 17.97 | 0.59 | 0.56 | 1.00x | 100.0% | 0.05x | 2 / 1 | none | pass (3/3) |
| 10 | Hadoop (2 Workers) | 3 | 17.05 | 0.58 | 0.59 | 1.05x | 52.7% | 0.05x | 2 / 2 | none | pass (3/3) |
| 10 | Hadoop (4 Workers) | 3 | 17.90 | 3.22 | 0.56 | 1.00x | 25.1% | 0.05x | 2 / 4 | run 1 | pass (3/3) |
| 200 | Standalone Python | 3 | 14.64 | 0.06 | 13.66 | - | - | 1.00x | - | none | baseline |
| 200 | Hadoop (1 Worker) | 3 | 44.24 | 0.59 | 4.52 | 1.00x | 100.0% | 0.33x | 7 / 1 | none | pass (3/3) |
| 200 | Hadoop (2 Workers) | 3 | 33.98 | 0.10 | 5.89 | 1.30x | 65.1% | 0.43x | 7 / 2 | none | pass (3/3) |
| 200 | Hadoop (4 Workers) | 3 | 29.96 | 0.54 | 6.67 | 1.48x | 36.9% | 0.49x | 7 / 4 | none | pass (3/3) |
| 500 | Standalone Python | 3 | 36.28 | 0.35 | 13.78 | - | - | 1.00x | - | none | baseline |
| 500 | Hadoop (1 Worker) | 3 | 86.58 | 0.02 | 5.77 | 1.00x | 100.0% | 0.42x | 16 / 1 | none | pass (3/3) |
| 500 | Hadoop (2 Workers) | 3 | 54.02 | 1.06 | 9.26 | 1.60x | 80.1% | 0.67x | 16 / 2 | none | pass (3/3) |
| 500 | Hadoop (4 Workers) | 3 | 44.19 | 0.62 | 11.31 | 1.96x | 49.0% | 0.82x | 17 / 4 | none | pass (3/3) |
| 1024 | Standalone Python | 3 | 76.05 | 0.25 | 13.47 | - | - | 1.00x | - | none | baseline |
| 1024 | Hadoop (1 Worker) | 3 | 157.13 | 1.19 | 6.52 | 1.00x | 100.0% | 0.48x | 32 / 1 | none | pass (3/3) |
| 1024 | Hadoop (2 Workers) | 3 | 90.22 | 0.50 | 11.35 | 1.74x | 87.1% | 0.84x | 32 / 2 | none | pass (3/3) |
| 1024 | Hadoop (4 Workers) | 3 | 67.32 | 1.21 | 15.21 | 2.33x | 58.4% | 1.13x | 33 / 4 | none | pass (3/3) |

## Flagged Outliers (>20% Deviation from Median)

| Dataset (MB) | Mode | Run | Elapsed (s) | Group Median (s) | Deviation (%) |
|---:|---|---:|---:|---:|---:|
| 10 | hadoop_4w | 1 | 22.95 | 17.90 | +28.2% |

## Hadoop MapReduce Counter Averages

| Dataset (MB) | Configuration | Map Tasks | Reduce Tasks | Map Output Records | Shuffle (MB) | Avg CPU Time (s) | Unique Keys |
|---:|---|---:|---:|---:|---:|---:|---:|
| 10 | Hadoop (1 Worker) | 2 | 1 | 8,920 | 0.14 | 1.71 | 4,460 |
| 10 | Hadoop (2 Workers) | 2 | 2 | 8,920 | 0.14 | 2.38 | 4,460 |
| 10 | Hadoop (4 Workers) | 2 | 4 | 8,920 | 0.14 | 3.57 | 4,460 |
| 200 | Hadoop (1 Worker) | 7 | 1 | 31,066 | 0.50 | 6.32 | 4,438 |
| 200 | Hadoop (2 Workers) | 7 | 2 | 31,066 | 0.50 | 7.72 | 4,438 |
| 200 | Hadoop (4 Workers) | 7 | 4 | 31,066 | 0.50 | 10.94 | 4,438 |
| 500 | Hadoop (1 Worker) | 16 | 1 | 70,464 | 1.14 | 14.05 | 4,404 |
| 500 | Hadoop (2 Workers) | 16 | 2 | 70,464 | 1.14 | 15.88 | 4,404 |
| 500 | Hadoop (4 Workers) | 17 | 4 | 70,464 | 1.14 | 57.47 | 4,404 |
| 1024 | Hadoop (1 Worker) | 32 | 1 | 140,928 | 2.28 | 27.88 | 4,404 |
| 1024 | Hadoop (2 Workers) | 32 | 2 | 140,928 | 2.28 | 34.11 | 4,404 |
| 1024 | Hadoop (4 Workers) | 33 | 4 | 140,928 | 2.28 | 229.65 | 4,404 |
