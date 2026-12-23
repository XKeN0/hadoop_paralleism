# CST435 Hadoop MapReduce Performance Benchmark Results

## Execution Time (Median), Speedup & Efficiency Summary

| Dataset (MB) | Configuration | Median Time (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Speedup vs Standalone | Efficiency (%) | Map / Reduce Tasks | Verified |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 50 | Standalone Python (1 container) | 2.04 | 0.01 | 24.57 | - | 1.00x | - | - | baseline |
| 50 | Hadoop YARN (1 NodeManager) | 23.09 | 0.52 | 2.17 | 1.00x | 0.09x | 100.0% | 2 / 1 | pass (5/5) |
| 50 | Hadoop YARN (2 NodeManagers) | 19.92 | 0.11 | 2.51 | 1.16x | 0.10x | 58.0% | 2 / 2 | pass (5/5) |
| 50 | Hadoop YARN (4 NodeManagers) | 18.94 | 0.10 | 2.64 | 1.22x | 0.11x | 30.5% | 2 / 4 | pass (5/5) |
| 200 | Standalone Python (1 container) | 8.58 | 0.04 | 23.31 | - | 1.00x | - | - | baseline |
| 200 | Hadoop YARN (1 NodeManager) | 48.99 | 0.65 | 4.08 | 1.00x | 0.18x | 100.0% | 7 / 1 | pass (5/5) |
| 200 | Hadoop YARN (2 NodeManagers) | 31.05 | 0.16 | 6.44 | 1.58x | 0.28x | 78.9% | 7 / 2 | pass (5/5) |
| 200 | Hadoop YARN (4 NodeManagers) | 27.93 | 1.21 | 7.16 | 1.75x | 0.31x | 43.9% | 7 / 4 | pass (5/5) |
| 2048 | Standalone Python (1 container) | 94.74 | 2.14 | 21.62 | - | 1.00x | - | - | baseline |
| 2048 | Hadoop YARN (1 NodeManager) | 336.98 | 1.05 | 6.08 | 1.00x | 0.28x | 100.0% | 64 / 1 | pass (5/5) |
| 2048 | Hadoop YARN (2 NodeManagers) | 170.36 | 2.18 | 12.02 | 1.98x | 0.56x | 98.9% | 64 / 2 | pass (5/5) |
| 2048 | Hadoop YARN (4 NodeManagers) | 113.35 | 0.99 | 18.07 | 2.97x | 0.84x | 74.3% | 64 / 4 | pass (5/5) |
