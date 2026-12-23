# CST435 Benchmark Statistical Analysis

Metrics use **median** execution time across trials (robust to cold-cache / GC spikes) alongside sample **standard deviation**. Runs deviating more than **20%** from their group median are flagged as outliers.

## Performance, Speedup & Efficiency Summary

| Dataset (MB) | Configuration | Runs | Median (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Parallel Efficiency | Speedup vs Standalone | Map / Reduce | Outliers | Verified |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 50 | Standalone Python | 3 | 2.02 | 0.01 | 24.73 | - | - | 1.00x | - | none | baseline |
| 50 | Hadoop (1 Worker) | 3 | 23.95 | 0.51 | 2.09 | 1.00x | 100.0% | 0.08x | 2 / 1 | none | pass (3/3) |
| 50 | Hadoop (2 Workers) | 3 | 19.98 | 0.19 | 2.50 | 1.20x | 59.9% | 0.10x | 2 / 2 | none | pass (3/3) |
| 50 | Hadoop (4 Workers) | 3 | 18.93 | 0.60 | 2.64 | 1.27x | 31.6% | 0.11x | 2 / 4 | none | pass (3/3) |
| 200 | Standalone Python | 3 | 8.57 | 0.03 | 23.34 | - | - | 1.00x | - | none | baseline |
| 200 | Hadoop (1 Worker) | 3 | 49.05 | 0.09 | 4.08 | 1.00x | 100.0% | 0.17x | 7 / 1 | none | pass (3/3) |
| 200 | Hadoop (2 Workers) | 3 | 30.93 | 0.08 | 6.47 | 1.59x | 79.3% | 0.28x | 7 / 2 | none | pass (3/3) |
| 200 | Hadoop (4 Workers) | 3 | 27.17 | 1.05 | 7.36 | 1.81x | 45.1% | 0.32x | 7 / 4 | none | pass (3/3) |
| 500 | Standalone Python | 3 | 21.92 | 0.07 | 22.81 | - | - | 1.00x | - | none | baseline |
| 500 | Hadoop (1 Worker) | 3 | 94.48 | 0.28 | 5.29 | 1.00x | 100.0% | 0.23x | 16 / 1 | none | pass (3/3) |
| 500 | Hadoop (2 Workers) | 3 | 53.06 | 2.25 | 9.42 | 1.78x | 89.0% | 0.41x | 16 / 2 | none | pass (3/3) |
| 500 | Hadoop (4 Workers) | 3 | 39.47 | 0.97 | 12.67 | 2.39x | 59.8% | 0.56x | 16 / 4 | none | pass (3/3) |

## Flagged Outliers (>20% Deviation from Median)

No runs deviated by more than 20% from their group median.

## Hadoop MapReduce Counter Averages

| Dataset (MB) | Configuration | Map Tasks | Reduce Tasks | Map Output Records | Shuffle (MB) | Avg CPU Time (s) | Unique Keys |
|---:|---|---:|---:|---:|---:|---:|---:|
| 50 | Hadoop (1 Worker) | 2 | 1 | 10,000 | 0.17 | 2.50 | 5,000 |
| 50 | Hadoop (2 Workers) | 2 | 2 | 10,000 | 0.17 | 3.32 | 5,000 |
| 50 | Hadoop (4 Workers) | 2 | 4 | 10,000 | 0.17 | 4.36 | 5,000 |
| 200 | Hadoop (1 Worker) | 7 | 1 | 35,000 | 0.60 | 6.51 | 5,000 |
| 200 | Hadoop (2 Workers) | 7 | 2 | 35,000 | 0.60 | 8.16 | 5,000 |
| 200 | Hadoop (4 Workers) | 7 | 4 | 35,000 | 0.60 | 12.17 | 5,000 |
| 500 | Hadoop (1 Worker) | 16 | 1 | 80,000 | 1.37 | 14.30 | 5,000 |
| 500 | Hadoop (2 Workers) | 16 | 2 | 80,000 | 1.37 | 16.32 | 5,000 |
| 500 | Hadoop (4 Workers) | 16 | 4 | 80,000 | 1.37 | 21.65 | 5,000 |
