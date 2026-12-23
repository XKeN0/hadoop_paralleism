# CST435 Hadoop MapReduce Performance Benchmark Results

## Execution Time, Speedup & Efficiency Summary

| Dataset (MB) | Configuration | Avg Time (s) | Std Dev (s) | Throughput (MB/s) | Speedup vs 1W | Speedup vs Standalone | Efficiency (%) | Map Tasks | Verified |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 50 | Standalone Python (1 container) | 6.25 | 0.20 | 8.01 | - | 1.00x | - | - | baseline |
| 50 | Hadoop YARN (1 NodeManager) | 46.12 | 1.26 | 1.08 | 1.00x | 0.14x | 100.0% | 4 | pass |
| 50 | Hadoop YARN (2 NodeManagers) | 31.28 | 1.13 | 1.60 | 1.47x | 0.20x | 73.7% | 4 | pass |
| 50 | Hadoop YARN (4 NodeManagers) | 23.89 | 0.56 | 2.09 | 1.93x | 0.26x | 48.3% | 4 | pass |
| 200 | Standalone Python (1 container) | 23.77 | 0.25 | 8.41 | - | 1.00x | - | - | baseline |
| 200 | Hadoop YARN (1 NodeManager) | 100.03 | 1.38 | 2.00 | 1.00x | 0.24x | 100.0% | 13 | pass |
| 200 | Hadoop YARN (2 NodeManagers) | 61.01 | 1.14 | 3.28 | 1.64x | 0.39x | 82.0% | 13 | pass |
| 200 | Hadoop YARN (4 NodeManagers) | 40.23 | 1.38 | 4.97 | 2.49x | 0.59x | 62.2% | 13 | pass |
| 500 | Standalone Python (1 container) | 59.24 | 0.37 | 8.44 | - | 1.00x | - | - | baseline |
| 500 | Hadoop YARN (1 NodeManager) | 237.11 | 40.70 | 2.11 | 1.00x | 0.25x | 100.0% | 32 | pass |
| 500 | Hadoop YARN (2 NodeManagers) | 131.11 | 11.63 | 3.81 | 1.81x | 0.45x | 90.4% | 32 | pass |
| 500 | Hadoop YARN (4 NodeManagers) | 78.26 | 3.66 | 6.39 | 3.03x | 0.76x | 75.7% | 32 | pass |

## Hadoop MapReduce Counter Breakdown (Averages)

| Dataset (MB) | Configuration | Map Output Records | Shuffle (MB) | Avg CPU Time (s) | Unique Words |
|---:|---|---:|---:|---:|---:|
| 50 | Hadoop YARN (1 NodeManager) | 20,000 | 0.33 | 7.87 | 5,000 |
| 50 | Hadoop YARN (2 NodeManagers) | 20,000 | 0.33 | 8.88 | 5,000 |
| 50 | Hadoop YARN (4 NodeManagers) | 20,000 | 0.33 | 8.98 | 5,000 |
| 200 | Hadoop YARN (1 NodeManager) | 65,000 | 1.10 | 21.29 | 5,000 |
| 200 | Hadoop YARN (2 NodeManagers) | 65,000 | 1.10 | 24.06 | 5,000 |
| 200 | Hadoop YARN (4 NodeManagers) | 65,000 | 1.10 | 24.63 | 5,000 |
| 500 | Hadoop YARN (1 NodeManager) | 160,000 | 2.71 | 49.08 | 5,000 |
| 500 | Hadoop YARN (2 NodeManagers) | 160,000 | 2.71 | 54.20 | 5,000 |
| 500 | Hadoop YARN (4 NodeManagers) | 160,000 | 2.71 | 52.80 | 5,000 |
