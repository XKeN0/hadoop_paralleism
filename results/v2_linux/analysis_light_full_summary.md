# CST435 Benchmark Statistical Analysis

Metrics use **median** execution time across trials (robust to cold-cache / GC spikes) alongside sample **standard deviation**. Runs deviating more than **20%** from their group median are flagged as outliers.

## Performance, Speedup & Efficiency Summary

| Dataset (MB) | Configuration | Runs | Median (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Parallel Efficiency | Speedup vs Standalone | Map / Reduce | Outliers | Verified |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 50 | Standalone Python | 5 | 2.04 | 0.01 | 24.57 | - | - | 1.00x | - | none | baseline |
| 50 | Hadoop (1 Worker) | 5 | 23.09 | 0.52 | 2.17 | 1.00x | 100.0% | 0.09x | 2 / 1 | none | pass (5/5) |
| 50 | Hadoop (2 Workers) | 5 | 19.92 | 0.11 | 2.51 | 1.16x | 58.0% | 0.10x | 2 / 2 | none | pass (5/5) |
| 50 | Hadoop (4 Workers) | 5 | 18.94 | 0.10 | 2.64 | 1.22x | 30.5% | 0.11x | 2 / 4 | none | pass (5/5) |
| 200 | Standalone Python | 5 | 8.58 | 0.04 | 23.31 | - | - | 1.00x | - | none | baseline |
| 200 | Hadoop (1 Worker) | 5 | 48.99 | 0.65 | 4.08 | 1.00x | 100.0% | 0.18x | 7 / 1 | none | pass (5/5) |
| 200 | Hadoop (2 Workers) | 5 | 31.05 | 0.16 | 6.44 | 1.58x | 78.9% | 0.28x | 7 / 2 | none | pass (5/5) |
| 200 | Hadoop (4 Workers) | 5 | 27.93 | 1.21 | 7.16 | 1.75x | 43.9% | 0.31x | 7 / 4 | none | pass (5/5) |
| 2048 | Standalone Python | 5 | 94.74 | 2.14 | 21.62 | - | - | 1.00x | - | none | baseline |
| 2048 | Hadoop (1 Worker) | 5 | 336.98 | 1.05 | 6.08 | 1.00x | 100.0% | 0.28x | 64 / 1 | none | pass (5/5) |
| 2048 | Hadoop (2 Workers) | 5 | 170.36 | 2.18 | 12.02 | 1.98x | 98.9% | 0.56x | 64 / 2 | none | pass (5/5) |
| 2048 | Hadoop (4 Workers) | 5 | 113.35 | 0.99 | 18.07 | 2.97x | 74.3% | 0.84x | 64 / 4 | none | pass (5/5) |

## Flagged Outliers (>20% Deviation from Median)

No runs deviated by more than 20% from their group median.

## Hadoop MapReduce Counter Averages

| Dataset (MB) | Configuration | Map Tasks | Reduce Tasks | Map Output Records | Shuffle (MB) | Avg CPU Time (s) | Unique Keys |
|---:|---|---:|---:|---:|---:|---:|---:|
| 50 | Hadoop (1 Worker) | 2 | 1 | 10,000 | 0.17 | 2.41 | 5,000 |
| 50 | Hadoop (2 Workers) | 2 | 2 | 10,000 | 0.17 | 3.31 | 5,000 |
| 50 | Hadoop (4 Workers) | 2 | 4 | 10,000 | 0.17 | 4.30 | 5,000 |
| 200 | Hadoop (1 Worker) | 7 | 1 | 35,000 | 0.60 | 6.51 | 5,000 |
| 200 | Hadoop (2 Workers) | 7 | 2 | 35,000 | 0.60 | 7.95 | 5,000 |
| 200 | Hadoop (4 Workers) | 7 | 4 | 35,000 | 0.60 | 12.15 | 5,000 |
| 2048 | Hadoop (1 Worker) | 64 | 1 | 320,000 | 5.48 | 51.75 | 5,000 |
| 2048 | Hadoop (2 Workers) | 64 | 2 | 320,000 | 5.48 | 58.75 | 5,000 |
| 2048 | Hadoop (4 Workers) | 64 | 4 | 320,000 | 5.48 | 68.24 | 5,000 |
