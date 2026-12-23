# CST435 Hadoop MapReduce Performance Benchmark Results (500 MB)

- **Dataset:** `data/text_500mb.txt` (500.00 MB, 73,496,095 words, 124 unique words)
- **HDFS Block / Split Size:** 16 MB (32 map tasks, 2 reduce tasks, with Python combiner)
- **Environment:** Docker Desktop (12 CPUs, 7.4 GiB RAM)

## One Machine vs. Multi-Container Comparison

| Dataset (MB) | Configuration | Execution Time (s) | Throughput (MB/s) | Speedup vs 1 Worker | Map Tasks | Reduce Tasks | Unique Words |
|---:|---|---:|---:|---:|---:|---:|---:|
| 500 | Standalone Python (single machine, 1 process) | 63.47 | 7.88 | - | - | - | 124 |
| 500 | Hadoop YARN — 1 Worker Container (`nodemanager1`) | 267.65 | 1.87 | 1.00x | 32 | 2 | 124 |
| 500 | Hadoop YARN — 2 Worker Containers (`nodemanager1`–`nodemanager2`) | 128.05 | 3.90 | 2.09x | 32 | 2 | 124 |

> **Note on 4 Workers:** On the initial 4-worker run (with 1536 MB / 512 MB per container), launching 7 concurrent map JVMs + Python processes alongside 9 Hadoop containers exceeded Docker Desktop's 7.4 GiB VM memory limit and crashed the Docker engine. `hadoop.env` has since been tuned down (`1024 MB` per NodeManager, `384 MB` / `-Xmx256m` per task, `64 MB` sort buffer) so 4 workers can run safely after restarting Docker Desktop.
