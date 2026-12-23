# CST435 Hadoop MapReduce Performance Benchmark Results

## Execution Time (Median), Speedup & Efficiency Summary

| Dataset (MB) | Configuration | Median Time (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Speedup vs Standalone | Efficiency (%) | Map / Reduce Tasks | Verified |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 10 | Standalone Python (1 container) | 0.41 | 0.00 | 24.51 | - | 1.00x | - | - | baseline |
| 10 | Hadoop YARN (1 NodeManager) | 21.86 | 0.50 | 0.46 | 1.00x | 0.02x | 100.0% | 2 / 1 | pass (3/3) |
| 10 | Hadoop YARN (2 NodeManagers) | 19.85 | 1.08 | 0.50 | 1.10x | 0.02x | 55.0% | 2 / 2 | pass (3/3) |
| 10 | Hadoop YARN (4 NodeManagers) | 18.04 | 0.30 | 0.55 | 1.21x | 0.02x | 30.3% | 2 / 4 | pass (3/3) |
| 10 | Hadoop YARN (8 NodeManagers) | 20.12 | 0.61 | 0.50 | 1.09x | 0.02x | 13.6% | 2 / 8 | pass (3/3) |
| 200 | Standalone Python (1 container) | 8.53 | 0.04 | 23.44 | - | 1.00x | - | - | baseline |
| 200 | Hadoop YARN (1 NodeManager) | 30.10 | 0.20 | 6.64 | 1.00x | 0.28x | 100.0% | 2 / 1 | pass (3/3) |
| 200 | Hadoop YARN (2 NodeManagers) | 23.86 | 0.54 | 8.38 | 1.26x | 0.36x | 63.1% | 2 / 2 | pass (3/3) |
| 200 | Hadoop YARN (4 NodeManagers) | 22.02 | 0.48 | 9.08 | 1.37x | 0.39x | 34.2% | 2 / 4 | pass (3/3) |
| 200 | Hadoop YARN (8 NodeManagers) | 23.97 | 0.10 | 8.34 | 1.26x | 0.36x | 15.7% | 2 / 8 | pass (3/3) |
| 2048 | Standalone Python (1 container) | 96.44 | 2.12 | 21.24 | - | 1.00x | - | - | baseline |
| 2048 | Hadoop YARN (1 NodeManager) | 158.45 | 0.77 | 12.93 | 1.00x | 0.61x | 100.0% | 16 / 1 | pass (3/3) |
| 2048 | Hadoop YARN (2 NodeManagers) | 77.13 | 0.58 | 26.55 | 2.05x | 1.25x | 102.7% | 16 / 2 | pass (3/3) |
| 2048 | Hadoop YARN (4 NodeManagers) | 53.26 | 0.17 | 38.46 | 2.98x | 1.81x | 74.4% | 16 / 4 | pass (3/3) |
| 2048 | Hadoop YARN (8 NodeManagers) | 45.41 | 0.07 | 45.10 | 3.49x | 2.12x | 43.6% | 16 / 8 | pass (3/3) |
| 4096 | Standalone Python (1 container) | 186.95 | 4.57 | 21.91 | - | 1.00x | - | - | baseline |
| 4096 | Hadoop YARN (1 NodeManager) | 304.01 | 1.79 | 13.47 | 1.00x | 0.61x | 100.0% | 32 / 1 | pass (3/3) |
| 4096 | Hadoop YARN (2 NodeManagers) | 140.31 | 0.88 | 29.19 | 2.17x | 1.33x | 108.3% | 32 / 2 | pass (3/3) |
| 4096 | Hadoop YARN (4 NodeManagers) | 89.26 | 1.05 | 45.89 | 3.41x | 2.09x | 85.1% | 32 / 4 | pass (3/3) |
| 4096 | Hadoop YARN (8 NodeManagers) | 70.28 | 0.58 | 58.28 | 4.33x | 2.66x | 54.1% | 32 / 8 | pass (3/3) |
| 16384 | Standalone Python (1 container) | 745.57 | 2.54 | 21.98 | - | 1.00x | - | - | baseline |
| 16384 | Hadoop YARN (1 NodeManager) | 1170.05 | 0.14 | 14.00 | 1.00x | 0.64x | 100.0% | 128 / 1 | pass (3/3) |
| 16384 | Hadoop YARN (2 NodeManagers) | 505.64 | 4.66 | 32.40 | 2.31x | 1.47x | 115.7% | 128 / 2 | pass (3/3) |
| 16384 | Hadoop YARN (4 NodeManagers) | 306.26 | 1.11 | 53.50 | 3.82x | 2.43x | 95.5% | 128 / 4 | pass (3/3) |
| 16384 | Hadoop YARN (8 NodeManagers) | 225.52 | 2.64 | 72.65 | 5.19x | 3.31x | 64.9% | 129 / 8 | pass (3/3) |
