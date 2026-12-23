# CST435 Hadoop MapReduce Performance Benchmark Results

## Execution Time (Median), Speedup & Efficiency Summary

| Dataset (MB) | Configuration | Median Time (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Speedup vs Standalone | Efficiency (%) | Map / Reduce Tasks | Verified |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 50 | Standalone Python (1 container) | 6.15 | 0.11 | 8.13 | - | 1.00x | - | - | baseline |
| 50 | Hadoop YARN (1 NodeManager) | 32.62 | 0.58 | 1.53 | 1.00x | 0.19x | 100.0% | 2 / 1 | pass (5/5) |
| 50 | Hadoop YARN (2 NodeManagers) | 26.39 | 0.96 | 1.89 | 1.24x | 0.23x | 61.8% | 2 / 2 | pass (5/5) |
| 50 | Hadoop YARN (4 NodeManagers) | 25.67 | 0.07 | 1.95 | 1.27x | 0.24x | 31.8% | 2 / 4 | pass (5/5) |
| 200 | Standalone Python (1 container) | 26.32 | 0.25 | 7.60 | - | 1.00x | - | - | baseline |
| 200 | Hadoop YARN (1 NodeManager) | 68.12 | 3.95 | 2.94 | 1.00x | 0.39x | 100.0% | 7 / 1 | pass (5/5) |
| 200 | Hadoop YARN (2 NodeManagers) | 43.73 | 1.26 | 4.57 | 1.56x | 0.60x | 77.9% | 7 / 2 | pass (5/5) |
| 200 | Hadoop YARN (4 NodeManagers) | 34.77 | 1.28 | 5.75 | 1.96x | 0.76x | 49.0% | 7 / 4 | pass (5/5) |
| 2048 | Standalone Python (1 container) | 314.48 | 25.23 | 6.51 | - | 1.00x | - | - | baseline |
| 2048 | Hadoop YARN (1 NodeManager) | 520.13 | 178.83 | 3.94 | 1.00x | 0.60x | 100.0% | 64 / 1 | pass (5/5) |
| 2048 | Hadoop YARN (2 NodeManagers) | 236.43 | 4.95 | 8.66 | 2.20x | 1.33x | 110.0% | 64 / 2 | pass (5/5) |
| 2048 | Hadoop YARN (4 NodeManagers) | 143.85 | 5.76 | 14.24 | 3.62x | 2.19x | 90.4% | 64 / 4 | pass (5/5) |
