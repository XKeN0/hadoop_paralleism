# CST435 Benchmark Statistical Analysis

Metrics use **median** execution time across trials (robust to cold-cache / GC spikes) alongside sample **standard deviation**. Runs deviating more than **20%** from their group median are flagged as outliers.

## Performance, Speedup & Efficiency Summary

| Dataset (MB) | Configuration | Runs | Median (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Parallel Efficiency | Speedup vs Standalone | Map / Reduce | Outliers | Verified |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 10 | Standalone Python | 3 | 2.89 | 0.02 | 3.46 | - | - | 1.00x | - | none | baseline |
| 10 | Hadoop (1 Worker) | 3 | 24.93 | 0.03 | 0.40 | 1.00x | 100.0% | 0.12x | 2 / 1 | none | pass (3/3) |
| 10 | Hadoop (2 Workers) | 3 | 20.33 | 0.57 | 0.49 | 1.23x | 61.3% | 0.14x | 2 / 2 | none | pass (3/3) |
| 10 | Hadoop (4 Workers) | 3 | 18.92 | 0.09 | 0.53 | 1.32x | 32.9% | 0.15x | 2 / 4 | none | pass (3/3) |
| 10 | Hadoop (8 Workers) | 3 | 21.08 | 0.11 | 0.47 | 1.18x | 14.8% | 0.14x | 2 / 8 | none | pass (3/3) |
| 200 | Standalone Python | 3 | 56.46 | 0.11 | 3.54 | - | - | 1.00x | - | none | baseline |
| 200 | Hadoop (1 Worker) | 3 | 98.30 | 0.04 | 2.03 | 1.00x | 100.0% | 0.57x | 7 / 1 | none | pass (3/3) |
| 200 | Hadoop (2 Workers) | 3 | 48.16 | 0.13 | 4.15 | 2.04x | 102.1% | 1.17x | 7 / 2 | none | pass (3/3) |
| 200 | Hadoop (4 Workers) | 3 | 35.06 | 0.62 | 5.70 | 2.80x | 70.1% | 1.61x | 7 / 4 | none | pass (3/3) |
| 200 | Hadoop (8 Workers) | 3 | 32.17 | 1.03 | 6.22 | 3.06x | 38.2% | 1.76x | 7 / 8 | none | pass (3/3) |
| 500 | Standalone Python | 3 | 140.93 | 0.84 | 3.55 | - | - | 1.00x | - | none | baseline |
| 500 | Hadoop (1 Worker) | 3 | 218.99 | 0.31 | 2.28 | 1.00x | 100.0% | 0.64x | 16 / 1 | none | pass (3/3) |
| 500 | Hadoop (2 Workers) | 3 | 93.78 | 0.46 | 5.33 | 2.34x | 116.8% | 1.50x | 16 / 2 | none | pass (3/3) |
| 500 | Hadoop (4 Workers) | 3 | 62.09 | 1.64 | 8.05 | 3.53x | 88.2% | 2.27x | 16 / 4 | none | pass (3/3) |
| 500 | Hadoop (8 Workers) | 3 | 52.26 | 0.21 | 9.57 | 4.19x | 52.4% | 2.70x | 16 / 8 | none | pass (3/3) |
| 1024 | Standalone Python | 3 | 288.15 | 1.53 | 3.55 | - | - | 1.00x | - | none | baseline |
| 1024 | Hadoop (1 Worker) | 3 | 431.13 | 0.52 | 2.38 | 1.00x | 100.0% | 0.67x | 32 / 1 | none | pass (3/3) |
| 1024 | Hadoop (2 Workers) | 3 | 178.74 | 0.47 | 5.73 | 2.41x | 120.6% | 1.61x | 32 / 2 | none | pass (3/3) |
| 1024 | Hadoop (4 Workers) | 3 | 107.22 | 1.86 | 9.55 | 4.02x | 100.5% | 2.69x | 32 / 4 | none | pass (3/3) |
| 1024 | Hadoop (8 Workers) | 3 | 80.41 | 0.63 | 12.73 | 5.36x | 67.0% | 3.58x | 33 / 8 | none | pass (3/3) |

## Flagged Outliers (>20% Deviation from Median)

No runs deviated by more than 20% from their group median.

## Hadoop MapReduce Counter Averages

| Dataset (MB) | Configuration | Map Tasks | Reduce Tasks | Map Output Records | Shuffle (MB) | Avg CPU Time (s) | Unique Keys |
|---:|---|---:|---:|---:|---:|---:|---:|
| 10 | Hadoop (1 Worker) | 2 | 1 | 8,920 | 0.14 | 2.06 | 4,460 |
| 10 | Hadoop (2 Workers) | 2 | 2 | 8,920 | 0.14 | 2.96 | 4,460 |
| 10 | Hadoop (4 Workers) | 2 | 4 | 8,920 | 0.14 | 3.93 | 4,460 |
| 10 | Hadoop (8 Workers) | 2 | 8 | 8,920 | 0.14 | 9.06 | 4,460 |
| 200 | Hadoop (1 Worker) | 7 | 1 | 31,066 | 0.50 | 6.64 | 4,438 |
| 200 | Hadoop (2 Workers) | 7 | 2 | 31,066 | 0.50 | 8.37 | 4,438 |
| 200 | Hadoop (4 Workers) | 7 | 4 | 31,066 | 0.50 | 12.11 | 4,438 |
| 200 | Hadoop (8 Workers) | 7 | 8 | 31,066 | 0.50 | 20.31 | 4,438 |
| 500 | Hadoop (1 Worker) | 16 | 1 | 70,464 | 1.14 | 14.46 | 4,404 |
| 500 | Hadoop (2 Workers) | 16 | 2 | 70,464 | 1.14 | 16.67 | 4,404 |
| 500 | Hadoop (4 Workers) | 16 | 4 | 70,464 | 1.14 | 55.44 | 4,404 |
| 500 | Hadoop (8 Workers) | 16 | 8 | 70,464 | 1.14 | 284.71 | 4,404 |
| 1024 | Hadoop (1 Worker) | 32 | 1 | 140,928 | 2.28 | 27.57 | 4,404 |
| 1024 | Hadoop (2 Workers) | 32 | 2 | 140,928 | 2.28 | 31.24 | 4,404 |
| 1024 | Hadoop (4 Workers) | 32 | 4 | 140,928 | 2.28 | 120.15 | 4,404 |
| 1024 | Hadoop (8 Workers) | 33 | 8 | 140,928 | 2.28 | 475.04 | 4,404 |
