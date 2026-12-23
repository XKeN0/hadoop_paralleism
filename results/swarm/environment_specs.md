# Deployment Environment Specifications

Generated: `2026-12-23 05:51:00`

| Component | Specification |
|---|---|
| Deployment Mode | Docker Swarm (stack: `hadoop`) |
| Host Operating System | Linux 7.0.0-44-generic |
| Host CPU | Unknown (16 logical) |
| Host Physical RAM | 14.53 GiB |
| Docker Version | 29.10.1 (Ubuntu 26.04.1 LTS) |
| Docker VM Allocated Resources | 16 vCPUs, 14.53 GiB RAM |
| Apache Hadoop Version | Hadoop 3.2.1 |
| Container Python Version | Python 3.5.3 |
| Host Python Version | Python 3.12.16 |
| YARN NodeManager Pool (per worker) | 1024 MB RAM, 2 vcores (container limit: 1536 MB, 2.0 CPUs) |
| Cluster Scaling Ceiling | Multi-machine Docker Swarm across 2 physical/virtual node(s). |

## Docker Swarm Cluster Nodes

| Hostname | Role | Status | Availability |
|---|---|---|---|
| `ARiF` | Worker | Ready | Active |
| `arif-server` | Manager (Leader) | Ready | Active |
