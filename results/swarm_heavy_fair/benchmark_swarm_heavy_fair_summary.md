# CST435 Hadoop MapReduce Performance Benchmark Results

## Execution Time (Median), Speedup & Efficiency Summary

| Dataset (MB) | Configuration | Median Time (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Speedup vs Standalone | Efficiency (%) | Map / Reduce Tasks | Verified |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 10 | Standalone Python (1 container) | 0.82 | 0.00 | 12.14 | - | 1.00x | - | - | baseline |
| 10 | Hadoop YARN (1 NodeManager) | 17.97 | 0.59 | 0.56 | 1.00x | 0.05x | 100.0% | 2 / 1 | pass (3/3) |
| 10 | Hadoop YARN (2 NodeManagers) | 17.05 | 0.58 | 0.59 | 1.05x | 0.05x | 52.7% | 2 / 2 | pass (3/3) |
| 10 | Hadoop YARN (4 NodeManagers) | 17.90 | 3.22 | 0.56 | 1.00x | 0.05x | 25.1% | 2 / 4 | pass (3/3) |
| 200 | Standalone Python (1 container) | 14.64 | 0.06 | 13.66 | - | 1.00x | - | - | baseline |
| 200 | Hadoop YARN (1 NodeManager) | 44.24 | 0.59 | 4.52 | 1.00x | 0.33x | 100.0% | 7 / 1 | pass (3/3) |
| 200 | Hadoop YARN (2 NodeManagers) | 33.98 | 0.10 | 5.89 | 1.30x | 0.43x | 65.1% | 7 / 2 | pass (3/3) |
| 200 | Hadoop YARN (4 NodeManagers) | 29.96 | 0.54 | 6.67 | 1.48x | 0.49x | 36.9% | 7 / 4 | pass (3/3) |
| 500 | Standalone Python (1 container) | 36.28 | 0.35 | 13.78 | - | 1.00x | - | - | baseline |
| 500 | Hadoop YARN (1 NodeManager) | 86.58 | 0.02 | 5.77 | 1.00x | 0.42x | 100.0% | 16 / 1 | pass (3/3) |
| 500 | Hadoop YARN (2 NodeManagers) | 54.02 | 1.06 | 9.26 | 1.60x | 0.67x | 80.1% | 16 / 2 | pass (3/3) |
| 500 | Hadoop YARN (4 NodeManagers) | 44.19 | 0.62 | 11.31 | 1.96x | 0.82x | 49.0% | 17 / 4 | pass (3/3) |
| 1024 | Standalone Python (1 container) | 76.05 | 0.25 | 13.47 | - | 1.00x | - | - | baseline |
| 1024 | Hadoop YARN (1 NodeManager) | 157.13 | 1.19 | 6.52 | 1.00x | 0.48x | 100.0% | 32 / 1 | pass (3/3) |
| 1024 | Hadoop YARN (2 NodeManagers) | 90.22 | 0.50 | 11.35 | 1.74x | 0.84x | 87.1% | 32 / 2 | pass (3/3) |
| 1024 | Hadoop YARN (4 NodeManagers) | 67.32 | 1.21 | 15.21 | 2.33x | 1.13x | 58.4% | 33 / 4 | pass (3/3) |
