# CST435 Benchmark Statistical Analysis

Metrics use **median** execution time across trials (robust to cold-cache / GC spikes) alongside sample **standard deviation**. Runs deviating more than **20%** from their group median are flagged as outliers.

## Performance, Speedup & Efficiency Summary

| Dataset (MB) | Configuration | Runs | Median (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Parallel Efficiency | Speedup vs Standalone | Map / Reduce | Outliers | Verified |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 10 | Standalone Python | 3 | 0.41 | 0.00 | 24.51 | - | - | 1.00x | - | none | baseline |
| 10 | Hadoop (1 Worker) | 3 | 21.86 | 0.50 | 0.46 | 1.00x | 100.0% | 0.02x | 2 / 1 | none | pass (3/3) |
| 10 | Hadoop (2 Workers) | 3 | 19.85 | 1.08 | 0.50 | 1.10x | 55.0% | 0.02x | 2 / 2 | none | pass (3/3) |
| 10 | Hadoop (4 Workers) | 3 | 18.04 | 0.30 | 0.55 | 1.21x | 30.3% | 0.02x | 2 / 4 | none | pass (3/3) |
| 10 | Hadoop (8 Workers) | 3 | 20.12 | 0.61 | 0.50 | 1.09x | 13.6% | 0.02x | 2 / 8 | none | pass (3/3) |
| 200 | Standalone Python | 3 | 8.53 | 0.04 | 23.44 | - | - | 1.00x | - | none | baseline |
| 200 | Hadoop (1 Worker) | 3 | 30.10 | 0.20 | 6.64 | 1.00x | 100.0% | 0.28x | 2 / 1 | none | pass (3/3) |
| 200 | Hadoop (2 Workers) | 3 | 23.86 | 0.54 | 8.38 | 1.26x | 63.1% | 0.36x | 2 / 2 | none | pass (3/3) |
| 200 | Hadoop (4 Workers) | 3 | 22.02 | 0.48 | 9.08 | 1.37x | 34.2% | 0.39x | 2 / 4 | none | pass (3/3) |
| 200 | Hadoop (8 Workers) | 3 | 23.97 | 0.10 | 8.34 | 1.26x | 15.7% | 0.36x | 2 / 8 | none | pass (3/3) |
| 2048 | Standalone Python | 3 | 96.44 | 2.12 | 21.24 | - | - | 1.00x | - | none | baseline |
| 2048 | Hadoop (1 Worker) | 3 | 158.45 | 0.77 | 12.93 | 1.00x | 100.0% | 0.61x | 16 / 1 | none | pass (3/3) |
| 2048 | Hadoop (2 Workers) | 3 | 77.13 | 0.58 | 26.55 | 2.05x | 102.7% | 1.25x | 16 / 2 | none | pass (3/3) |
| 2048 | Hadoop (4 Workers) | 3 | 53.26 | 0.17 | 38.46 | 2.98x | 74.4% | 1.81x | 16 / 4 | none | pass (3/3) |
| 2048 | Hadoop (8 Workers) | 3 | 45.41 | 0.07 | 45.10 | 3.49x | 43.6% | 2.12x | 16 / 8 | none | pass (3/3) |
| 4096 | Standalone Python | 3 | 186.95 | 4.57 | 21.91 | - | - | 1.00x | - | none | baseline |
| 4096 | Hadoop (1 Worker) | 3 | 304.01 | 1.79 | 13.47 | 1.00x | 100.0% | 0.61x | 32 / 1 | none | pass (3/3) |
| 4096 | Hadoop (2 Workers) | 3 | 140.31 | 0.88 | 29.19 | 2.17x | 108.3% | 1.33x | 32 / 2 | none | pass (3/3) |
| 4096 | Hadoop (4 Workers) | 3 | 89.26 | 1.05 | 45.89 | 3.41x | 85.1% | 2.09x | 32 / 4 | none | pass (3/3) |
| 4096 | Hadoop (8 Workers) | 3 | 70.28 | 0.58 | 58.28 | 4.33x | 54.1% | 2.66x | 32 / 8 | none | pass (3/3) |
| 16384 | Standalone Python | 3 | 745.57 | 2.54 | 21.98 | - | - | 1.00x | - | none | baseline |
| 16384 | Hadoop (1 Worker) | 3 | 1170.05 | 0.14 | 14.00 | 1.00x | 100.0% | 0.64x | 128 / 1 | none | pass (3/3) |
| 16384 | Hadoop (2 Workers) | 3 | 505.64 | 4.66 | 32.40 | 2.31x | 115.7% | 1.47x | 128 / 2 | none | pass (3/3) |
| 16384 | Hadoop (4 Workers) | 3 | 306.26 | 1.11 | 53.50 | 3.82x | 95.5% | 2.43x | 128 / 4 | none | pass (3/3) |
| 16384 | Hadoop (8 Workers) | 3 | 225.52 | 2.64 | 72.65 | 5.19x | 64.9% | 3.31x | 129 / 8 | none | pass (3/3) |

## Flagged Outliers (>20% Deviation from Median)

No runs deviated by more than 20% from their group median.

## Hadoop MapReduce Counter Averages

| Dataset (MB) | Configuration | Map Tasks | Reduce Tasks | Map Output Records | Shuffle (MB) | Avg CPU Time (s) | Unique Keys |
|---:|---|---:|---:|---:|---:|---:|---:|
| 10 | Hadoop (1 Worker) | 2 | 1 | 10,000 | 0.16 | 2.09 | 5,000 |
| 10 | Hadoop (2 Workers) | 2 | 2 | 10,000 | 0.16 | 3.19 | 5,000 |
| 10 | Hadoop (4 Workers) | 2 | 4 | 10,000 | 0.16 | 4.05 | 5,000 |
| 10 | Hadoop (8 Workers) | 2 | 8 | 10,000 | 0.16 | 9.22 | 5,000 |
| 200 | Hadoop (1 Worker) | 2 | 1 | 10,000 | 0.18 | 2.99 | 5,000 |
| 200 | Hadoop (2 Workers) | 2 | 2 | 10,000 | 0.18 | 3.85 | 5,000 |
| 200 | Hadoop (4 Workers) | 2 | 4 | 10,000 | 0.18 | 4.83 | 5,000 |
| 200 | Hadoop (8 Workers) | 2 | 8 | 10,000 | 0.18 | 10.04 | 5,000 |
| 2048 | Hadoop (1 Worker) | 16 | 1 | 80,000 | 1.42 | 19.18 | 5,000 |
| 2048 | Hadoop (2 Workers) | 16 | 2 | 80,000 | 1.42 | 22.94 | 5,000 |
| 2048 | Hadoop (4 Workers) | 16 | 4 | 80,000 | 1.42 | 29.80 | 5,000 |
| 2048 | Hadoop (8 Workers) | 16 | 8 | 80,000 | 1.42 | 196.12 | 5,000 |
| 4096 | Hadoop (1 Worker) | 32 | 1 | 160,000 | 2.84 | 36.94 | 5,000 |
| 4096 | Hadoop (2 Workers) | 32 | 2 | 160,000 | 2.84 | 43.36 | 5,000 |
| 4096 | Hadoop (4 Workers) | 32 | 4 | 160,000 | 2.84 | 53.70 | 5,000 |
| 4096 | Hadoop (8 Workers) | 32 | 8 | 160,000 | 2.84 | 223.62 | 5,000 |
| 16384 | Hadoop (1 Worker) | 128 | 1 | 640,000 | 11.36 | 143.01 | 5,000 |
| 16384 | Hadoop (2 Workers) | 128 | 2 | 640,000 | 11.36 | 162.44 | 5,000 |
| 16384 | Hadoop (4 Workers) | 128 | 4 | 640,000 | 11.36 | 195.39 | 5,000 |
| 16384 | Hadoop (8 Workers) | 129 | 8 | 640,000 | 11.37 | 447.03 | 5,000 |
