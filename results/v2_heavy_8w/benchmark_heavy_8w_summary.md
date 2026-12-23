# CST435 Hadoop MapReduce Performance Benchmark Results

## Execution Time (Median), Speedup & Efficiency Summary

| Dataset (MB) | Configuration | Median Time (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Speedup vs Standalone | Efficiency (%) | Map / Reduce Tasks | Verified |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 10 | Standalone Python (1 container) | 2.89 | 0.02 | 3.46 | - | 1.00x | - | - | baseline |
| 10 | Hadoop YARN (1 NodeManager) | 24.93 | 0.03 | 0.40 | 1.00x | 0.12x | 100.0% | 2 / 1 | pass (3/3) |
| 10 | Hadoop YARN (2 NodeManagers) | 20.33 | 0.57 | 0.49 | 1.23x | 0.14x | 61.3% | 2 / 2 | pass (3/3) |
| 10 | Hadoop YARN (4 NodeManagers) | 18.92 | 0.09 | 0.53 | 1.32x | 0.15x | 32.9% | 2 / 4 | pass (3/3) |
| 10 | Hadoop YARN (8 NodeManagers) | 21.08 | 0.11 | 0.47 | 1.18x | 0.14x | 14.8% | 2 / 8 | pass (3/3) |
| 200 | Standalone Python (1 container) | 56.46 | 0.11 | 3.54 | - | 1.00x | - | - | baseline |
| 200 | Hadoop YARN (1 NodeManager) | 98.30 | 0.04 | 2.03 | 1.00x | 0.57x | 100.0% | 7 / 1 | pass (3/3) |
| 200 | Hadoop YARN (2 NodeManagers) | 48.16 | 0.13 | 4.15 | 2.04x | 1.17x | 102.1% | 7 / 2 | pass (3/3) |
| 200 | Hadoop YARN (4 NodeManagers) | 35.06 | 0.62 | 5.70 | 2.80x | 1.61x | 70.1% | 7 / 4 | pass (3/3) |
| 200 | Hadoop YARN (8 NodeManagers) | 32.17 | 1.03 | 6.22 | 3.06x | 1.76x | 38.2% | 7 / 8 | pass (3/3) |
| 500 | Standalone Python (1 container) | 140.93 | 0.84 | 3.55 | - | 1.00x | - | - | baseline |
| 500 | Hadoop YARN (1 NodeManager) | 218.99 | 0.31 | 2.28 | 1.00x | 0.64x | 100.0% | 16 / 1 | pass (3/3) |
| 500 | Hadoop YARN (2 NodeManagers) | 93.78 | 0.46 | 5.33 | 2.34x | 1.50x | 116.8% | 16 / 2 | pass (3/3) |
| 500 | Hadoop YARN (4 NodeManagers) | 62.09 | 1.64 | 8.05 | 3.53x | 2.27x | 88.2% | 16 / 4 | pass (3/3) |
| 500 | Hadoop YARN (8 NodeManagers) | 52.26 | 0.21 | 9.57 | 4.19x | 2.70x | 52.4% | 16 / 8 | pass (3/3) |
| 1024 | Standalone Python (1 container) | 288.15 | 1.53 | 3.55 | - | 1.00x | - | - | baseline |
| 1024 | Hadoop YARN (1 NodeManager) | 431.13 | 0.52 | 2.38 | 1.00x | 0.67x | 100.0% | 32 / 1 | pass (3/3) |
| 1024 | Hadoop YARN (2 NodeManagers) | 178.74 | 0.47 | 5.73 | 2.41x | 1.61x | 120.6% | 32 / 2 | pass (3/3) |
| 1024 | Hadoop YARN (4 NodeManagers) | 107.22 | 1.86 | 9.55 | 4.02x | 2.69x | 100.5% | 32 / 4 | pass (3/3) |
| 1024 | Hadoop YARN (8 NodeManagers) | 80.41 | 0.63 | 12.73 | 5.36x | 3.58x | 67.0% | 33 / 8 | pass (3/3) |
