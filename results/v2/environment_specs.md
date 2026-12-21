# Deployment Environment Specifications

Generated: `2026-12-21 10:55:41`

| Component | Specification |
|---|---|
| Host Operating System | Windows 11 |
| Host CPU | AMD Ryzen 5 8645HS w/ Radeon 760M Graphics (6 physical / 12 logical) |
| Host Physical RAM | 15.31 GiB |
| Docker Version | 29.10.2 (Docker Desktop) |
| Docker VM Allocated Resources | 12 vCPUs, 7.41 GiB RAM |
| Apache Hadoop Version | Hadoop 3.2.1 |
| Container Python Version | Python 3.5.3 |
| Host Python Version | Python 3.12.6 |
| YARN NodeManager Pool (per worker) | 1024 MB RAM, 2 vcores (container limit: 1536 MB, 2.0 CPUs) |
| Cluster Scaling Ceiling | Maximum tested: **4 NodeManagers** (8 workers skipped: Docker VM has 7.41 GiB RAM and host has 6 physical / 12 logical CPU cores; 8 NodeManagers + 5 master/storage containers would exceed Docker memory limits and heavily oversubscribe physical cores). |
