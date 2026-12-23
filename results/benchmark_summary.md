# CST435 Hadoop MapReduce Performance Benchmark Results

## Execution Time, Speedup & Efficiency Summary

| Dataset (MB) | Configuration | Avg Time (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Efficiency (%) | Map Tasks |
|---:|---|---:|---:|---:|---:|---:|---:|
| 50 | Standalone Python (1 container) | 6.17 | 0.00 | 8.10 | - | - | - |
| 50 | Hadoop YARN (1 NodeManager) | 36.33 | 0.00 | 1.38 | 1.00x | 100.0% | 2 |
| 50 | Hadoop YARN (2 NodeManagers) | 33.50 | 0.00 | 1.49 | 1.08x | 54.2% | 2 |
| 50 | Hadoop YARN (4 NodeManagers) | 31.71 | 0.00 | 1.58 | 1.15x | 28.6% | 3 |
