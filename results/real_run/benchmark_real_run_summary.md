# CST435 Hadoop MapReduce Performance Benchmark Results

## Execution Time (Median), Speedup & Efficiency Summary

| Dataset (MB) | Configuration | Median Time (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Speedup vs Standalone | Efficiency (%) | Map / Reduce Tasks | Verified |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 10 | Standalone Python (1 container) | 0.82 | 0.00 | 12.14 | - | 1.00x | - | - | baseline |
| 10 | Hadoop YARN (1 NodeManager) | 17.95 | 10.91 | 0.56 | 1.00x | 0.05x | 100.0% | 2 / 1 | pass (5/5) |
| 10 | Hadoop YARN (2 NodeManagers) | 17.00 | 8.98 | 0.59 | 1.06x | 0.05x | 52.8% | 2 / 2 | pass (5/5) |
| 10 | Hadoop YARN (4 NodeManagers) | 17.00 | 10.71 | 0.59 | 1.06x | 0.05x | 26.4% | 2 / 4 | pass (5/5) |
| 500 | Standalone Python (1 container) | 36.48 | 0.09 | 13.71 | - | 1.00x | - | - | baseline |
| 500 | Hadoop YARN (1 NodeManager) | 82.74 | 0.86 | 6.04 | 1.00x | 0.44x | 100.0% | 16 / 1 | pass (5/5) |
| 500 | Hadoop YARN (2 NodeManagers) | 53.11 | 0.12 | 9.41 | 1.56x | 0.69x | 77.9% | 16 / 2 | pass (5/5) |
| 500 | Hadoop YARN (4 NodeManagers) | 43.19 | 0.44 | 11.58 | 1.92x | 0.84x | 47.9% | 16 / 4 | pass (5/5) |
| 1024 | Standalone Python (1 container) | 76.14 | 0.84 | 13.45 | - | 1.00x | - | - | baseline |
| 1024 | Hadoop YARN (1 NodeManager) | 151.07 | 0.94 | 6.78 | 1.00x | 0.50x | 100.0% | 32 / 1 | pass (5/5) |
| 1024 | Hadoop YARN (2 NodeManagers) | 87.36 | 0.85 | 11.72 | 1.73x | 0.87x | 86.5% | 32 / 2 | pass (5/5) |
| 1024 | Hadoop YARN (4 NodeManagers) | 67.48 | 1.38 | 15.18 | 2.24x | 1.13x | 56.0% | 32 / 4 | pass (5/5) |
| 2048 | Standalone Python (1 container) | 153.16 | 1.13 | 13.37 | - | 1.00x | - | - | baseline |
| 2048 | Hadoop YARN (1 NodeManager) | 289.09 | 1.52 | 7.08 | 1.00x | 0.53x | 100.0% | 64 / 1 | pass (5/5) |
| 2048 | Hadoop YARN (2 NodeManagers) | 156.02 | 1.49 | 13.13 | 1.85x | 0.98x | 92.6% | 64 / 2 | pass (5/5) |
| 2048 | Hadoop YARN (4 NodeManagers) | 114.49 | 2.80 | 17.89 | 2.53x | 1.34x | 63.1% | 64 / 4 | pass (5/5) |
| 4096 | Standalone Python (1 container) | 306.51 | 1.40 | 13.36 | - | 1.00x | - | - | baseline |
| 4096 | Hadoop YARN (1 NodeManager) | 557.09 | 4.23 | 7.35 | 1.00x | 0.55x | 100.0% | 128 / 1 | pass (5/5) |
| 4096 | Hadoop YARN (2 NodeManagers) | 293.81 | 1.85 | 13.94 | 1.90x | 1.04x | 94.8% | 128 / 2 | pass (5/5) |
| 4096 | Hadoop YARN (4 NodeManagers) | 210.79 | 2.34 | 19.43 | 2.64x | 1.45x | 66.1% | 128 / 4 | pass (5/5) |
