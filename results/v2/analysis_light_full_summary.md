# CST435 Benchmark Statistical Analysis

Metrics use **median** execution time across trials (robust to cold-cache / GC spikes) alongside sample **standard deviation**. Runs deviating more than **20%** from their group median are flagged as outliers.

## Performance, Speedup & Efficiency Summary

| Dataset (MB) | Configuration | Runs | Median (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Parallel Efficiency | Speedup vs Standalone | Map / Reduce | Outliers | Verified |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 50 | Standalone Python | 5 | 6.15 | 0.11 | 8.13 | - | - | 1.00x | - | none | baseline |
| 50 | Hadoop (1 Worker) | 5 | 32.62 | 0.58 | 1.53 | 1.00x | 100.0% | 0.19x | 2 / 1 | none | pass (5/5) |
| 50 | Hadoop (2 Workers) | 5 | 26.39 | 0.96 | 1.89 | 1.24x | 61.8% | 0.23x | 2 / 2 | none | pass (5/5) |
| 50 | Hadoop (4 Workers) | 5 | 25.67 | 0.07 | 1.95 | 1.27x | 31.8% | 0.24x | 2 / 4 | none | pass (5/5) |
| 200 | Standalone Python | 5 | 26.32 | 0.25 | 7.60 | - | - | 1.00x | - | none | baseline |
| 200 | Hadoop (1 Worker) | 5 | 68.12 | 3.95 | 2.94 | 1.00x | 100.0% | 0.39x | 7 / 1 | none | pass (5/5) |
| 200 | Hadoop (2 Workers) | 5 | 43.73 | 1.26 | 4.57 | 1.56x | 77.9% | 0.60x | 7 / 2 | none | pass (5/5) |
| 200 | Hadoop (4 Workers) | 5 | 34.77 | 1.28 | 5.75 | 1.96x | 49.0% | 0.76x | 7 / 4 | none | pass (5/5) |
| 2048 | Standalone Python | 5 | 314.48 | 25.23 | 6.51 | - | - | 1.00x | - | none | baseline |
| 2048 | Hadoop (1 Worker) | 5 | 520.13 | 178.83 | 3.94 | 1.00x | 100.0% | 0.60x | 64 / 1 | run 4 | pass (5/5) |
| 2048 | Hadoop (2 Workers) | 5 | 236.43 | 4.95 | 8.66 | 2.20x | 110.0% | 1.33x | 64 / 2 | none | pass (5/5) |
| 2048 | Hadoop (4 Workers) | 5 | 143.85 | 5.76 | 14.24 | 3.62x | 90.4% | 2.19x | 64 / 4 | none | pass (5/5) |

## Flagged Outliers (>20% Deviation from Median)

| Dataset (MB) | Mode | Run | Elapsed (s) | Group Median (s) | Deviation (%) |
|---:|---|---:|---:|---:|---:|
| 2048 | hadoop_1w | 4 | 915.06 | 520.13 | +75.9% |

## Hadoop MapReduce Counter Averages

| Dataset (MB) | Configuration | Map Tasks | Reduce Tasks | Map Output Records | Shuffle (MB) | Avg CPU Time (s) | Unique Keys |
|---:|---|---:|---:|---:|---:|---:|---:|
| 50 | Hadoop (1 Worker) | 2 | 1 | 10,000 | 0.17 | 3.86 | 5,000 |
| 50 | Hadoop (2 Workers) | 2 | 2 | 10,000 | 0.17 | 5.11 | 5,000 |
| 50 | Hadoop (4 Workers) | 2 | 4 | 10,000 | 0.17 | 6.91 | 5,000 |
| 200 | Hadoop (1 Worker) | 7 | 1 | 35,000 | 0.60 | 12.36 | 5,000 |
| 200 | Hadoop (2 Workers) | 7 | 2 | 35,000 | 0.60 | 13.33 | 5,000 |
| 200 | Hadoop (4 Workers) | 7 | 4 | 35,000 | 0.60 | 17.81 | 5,000 |
| 2048 | Hadoop (1 Worker) | 64 | 1 | 320,000 | 5.48 | 100.93 | 5,000 |
| 2048 | Hadoop (2 Workers) | 64 | 2 | 320,000 | 5.48 | 102.21 | 5,000 |
| 2048 | Hadoop (4 Workers) | 64 | 4 | 320,000 | 5.48 | 111.60 | 5,000 |
