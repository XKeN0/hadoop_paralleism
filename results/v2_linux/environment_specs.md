# Deployment Environment Specifications

Generated: `2026-12-22 13:36:24`

| Component | Specification |
|---|---|
| Host Operating System | Linux 7.0.0-44-generic |
| Host CPU | Unknown (16 logical) |
| Host Physical RAM | 14.53 GiB |
| Docker Version | 29.10.1 (Ubuntu 26.04.1 LTS) |
| Docker VM Allocated Resources | 16 vCPUs, 14.53 GiB RAM |
| Apache Hadoop Version | Hadoop 3.2.1 |
| Container Python Version | Python 3.5.3 |
| Host Python Version | Python 3.12.16 |
| YARN NodeManager Pool (per worker) | 1024 MB RAM, 2 vcores (container limit: 1536 MB, 2.0 CPUs) |
| Cluster Scaling Ceiling | Maximum tested: **4 NodeManagers** (8 workers skipped: Docker VM has 14.53 GiB RAM and host has 16 logical CPU cores; 8 NodeManagers + 5 master/storage containers would exceed Docker memory limits and heavily oversubscribe physical cores). |
