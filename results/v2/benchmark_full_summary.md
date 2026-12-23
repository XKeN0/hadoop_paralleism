# CST435 Hadoop MapReduce Performance Benchmark Results

## Execution Time (Median), Speedup & Efficiency Summary

| Dataset (MB) | Configuration | Median Time (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Speedup vs Standalone | Efficiency (%) | Map / Reduce Tasks | Verified |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 50 | Standalone Python (1 container) | 2.02 | 0.01 | 24.73 | - | 1.00x | - | - | baseline |
| 50 | Hadoop YARN (1 NodeManager) | 23.95 | 0.51 | 2.09 | 1.00x | 0.08x | 100.0% | 2 / 1 | pass (3/3) |
| 50 | Hadoop YARN (2 NodeManagers) | 19.98 | 0.19 | 2.50 | 1.20x | 0.10x | 59.9% | 2 / 2 | pass (3/3) |
| 50 | Hadoop YARN (4 NodeManagers) | 18.93 | 0.60 | 2.64 | 1.27x | 0.11x | 31.6% | 2 / 4 | pass (3/3) |
| 200 | Standalone Python (1 container) | 8.57 | 0.03 | 23.34 | - | 1.00x | - | - | baseline |
| 200 | Hadoop YARN (1 NodeManager) | 49.05 | 0.09 | 4.08 | 1.00x | 0.17x | 100.0% | 7 / 1 | pass (3/3) |
| 200 | Hadoop YARN (2 NodeManagers) | 30.93 | 0.08 | 6.47 | 1.59x | 0.28x | 79.3% | 7 / 2 | pass (3/3) |
| 200 | Hadoop YARN (4 NodeManagers) | 27.17 | 1.05 | 7.36 | 1.81x | 0.32x | 45.1% | 7 / 4 | pass (3/3) |
| 500 | Standalone Python (1 container) | 21.92 | 0.07 | 22.81 | - | 1.00x | - | - | baseline |
| 500 | Hadoop YARN (1 NodeManager) | 94.48 | 0.28 | 5.29 | 1.00x | 0.23x | 100.0% | 16 / 1 | pass (3/3) |
| 500 | Hadoop YARN (2 NodeManagers) | 53.06 | 2.25 | 9.42 | 1.78x | 0.41x | 89.0% | 16 / 2 | pass (3/3) |
| 500 | Hadoop YARN (4 NodeManagers) | 39.47 | 0.97 | 12.67 | 2.39x | 0.56x | 59.8% | 16 / 4 | pass (3/3) |
