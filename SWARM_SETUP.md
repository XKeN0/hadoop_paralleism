# Multi-Machine Docker Swarm Setup (CST435 Hadoop Cluster)

This guide deploys the Hadoop 3.2.1 cluster in `docker-stack.yml` across **multiple physical machines** using Docker Swarm:

- **Manager Node:** 16-core Ubuntu Server (runs `namenode`, `resourcemanager`, `historyserver`, `datanode1`, and optional `nodemanager2`–`nodemanager8`).
- **Worker Node(s):** Your Fedora dual-boot laptop and teammates' Windows/WSL2 laptops (runs `datanode2`, `nodemanager1`, and spread replicas of `nodemanager2`–`nodemanager8`).

> Single-host `docker-compose.yml` still works unchanged via `benchmark.py --backend compose` (the default).

---

## 1. Network & Static IP Setup

Docker Swarm requires these ports between all nodes:

| Port | Protocol | Purpose |
|---|---|---|
| `2377` | TCP | Cluster management |
| `7946` | TCP & UDP | Node discovery / gossip |
| `4789` | UDP | Overlay network (VXLAN data plane) |

### Option A: Direct University LAN (if peer-to-peer ports are open)
Assign static IPs (or DHCP reservations) on the LAN, then open Swarm ports:

**Ubuntu Server (Manager) — `ufw`:**
```bash
sudo ufw allow 2377/tcp
sudo ufw allow 7946/tcp
sudo ufw allow 7946/udp
sudo ufw allow 4789/udp
# Optional: Web UIs (HDFS :9870, YARN :8088, History :8188)
sudo ufw allow 9870/tcp
sudo ufw allow 8088/tcp
sudo ufw allow 8188/tcp
sudo ufw reload
```

**Fedora Laptop (Worker) — `firewalld`:**
```bash
sudo firewall-cmd --add-port=2377/tcp --permanent
sudo firewall-cmd --add-port=7946/tcp --permanent
sudo firewall-cmd --add-port=7946/udp --permanent
sudo firewall-cmd --add-port=4789/udp --permanent
sudo firewall-cmd --reload
```

### Option B: Tailscale Fallback (recommended if campus LAN blocks UDP 4789 or for remote laptops)
Campus networks often isolate client devices or drop VXLAN (`4789/udp`). Installing **Tailscale** (free) on every node gives each machine a permanent static private IP (`100.x.y.z`) and tunnels Swarm traffic across LAN/NAT:

```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up
tailscale ip -4   # note this static 100.x.y.z IP for each machine
```

> **MTU note for Tailscale:** Tailscale uses a smaller MTU (`1280`). If containers hang during large MapReduce shuffles over Tailscale, pre-create the overlay network with MTU `1200` (or lower it inside `docker-stack.yml` under `networks.hadoop-net.driver_opts: { com.docker.network.driver.mtu: "1200" }`):
> ```bash
> docker network create --driver overlay --attachable --opt com.docker.network.driver.mtu=1200 hadoop_hadoop-net
> ```
> (If you use that command, set `external: true` or rename the network in `docker-stack.yml` so `docker stack deploy` reuses it.)

### Note for Teammates Using Windows + WSL2
1. **Verify the 2-machine Linux cluster first** (Ubuntu Server + Fedora) before adding WSL2 laptops.
2. **Windows 11:** Enable mirrored networking in `%UserProfile%\.wslconfig`, then run `wsl --shutdown`:
   ```ini
   [wsl2]
   networkingMode=mirrored
   ```
   Make sure Docker Engine is installed inside WSL2 (not relying on Docker Desktop's VM NAT) and allow ports `7946` and `4789` in Windows Firewall.
3. **Alternative (works on Windows 10 & 11):** Install Tailscale **inside** WSL2 so the WSL2 instance has its own reachable `100.x.y.z` IP, and run `docker swarm join --advertise-addr <WSL_TAILSCALE_IP> ...`.

---

## 2. Initialize Swarm & Join Workers

### On the Ubuntu Server (Manager)
Replace `<SERVER_IP>` with the server's static LAN IP (or Tailscale IP):
```bash
docker swarm init --advertise-addr <SERVER_IP>
```
Copy the printed `docker swarm join --token ... <SERVER_IP>:2377` command.

### On Each Worker (Fedora / WSL2)
Run the join command, passing that laptop's static LAN or Tailscale IP as `--advertise-addr`:
```bash
docker swarm join --token <SWARM_TOKEN> --advertise-addr <WORKER_IP> <SERVER_IP>:2377
```

### Verify Cluster Membership (on Manager)
```bash
docker node ls
```
All machines should appear with Status `Ready` and Availability `Active`.

---

## 3. Build / Distribute Custom Python Hadoop Images

`namenode` and `nodemanager*` use custom images built from `Dockerfile.python` (which adds `python3` to the `bde2020/hadoop-*` images).

### Option A: Build locally on each machine
On the **manager** (and every worker that runs NodeManagers):
```bash
docker build -f Dockerfile.python --build-arg BASE_IMAGE=bde2020/hadoop-namenode:2.0.0-hadoop3.2.1-java8 -t cst435-hadoop-namenode:latest .
docker build -f Dockerfile.python --build-arg BASE_IMAGE=bde2020/hadoop-nodemanager:2.0.0-hadoop3.2.1-java8 -t cst435-hadoop-nodemanager:latest .
```
*(Workers only need the `nodemanager` image; `datanode*` uses the public upstream image.)*

### Option B: Push to Docker Hub once (easiest for teammates)
On the manager:
```bash
docker tag cst435-hadoop-namenode:latest <youruser>/cst435-hadoop-namenode:latest
docker tag cst435-hadoop-nodemanager:latest <youruser>/cst435-hadoop-nodemanager:latest
docker push <youruser>/cst435-hadoop-namenode:latest
docker push <youruser>/cst435-hadoop-nodemanager:latest
```
Then deploy with those image names exported:
```bash
export NAMENODE_IMAGE=<youruser>/cst435-hadoop-namenode:latest
export NODEMANAGER_IMAGE=<youruser>/cst435-hadoop-nodemanager:latest
```

---

## 4. Deploy & Verify the Stack

Run from the repo root **on the Ubuntu Server (Manager)**:
```bash
docker stack deploy -c docker-stack.yml hadoop
```

Check task placement across physical nodes:
```bash
docker stack ps hadoop
```
- `namenode`, `resourcemanager`, `historyserver`, `datanode1`, `nodemanager2`, `nodemanager4` (and `nodemanager5`–`nodemanager8` when scaled to 8 workers) run on the **Manager** (16-core Ubuntu Server).
- `datanode2`, `nodemanager1`, and `nodemanager3` run on **Worker** node(s) (8-thread Fedora laptop — 5.0 CPUs total; spreads across teammates' laptops automatically if more workers join).
- *(Tip: if 2+ extra teammate laptops join for 8-worker runs, remove the `node.role == manager` constraint on `nodemanager5`–`nodemanager8` so Swarm spreads them across all laptops too.)*

Verify HDFS and YARN from the manager:
```bash
NN=$(docker ps -q -f label=com.docker.swarm.service.name=hadoop_namenode -f status=running)
RM=$(docker ps -q -f label=com.docker.swarm.service.name=hadoop_resourcemanager -f status=running)

docker exec "$NN" hdfs dfsadmin -safemode wait
docker exec "$NN" hdfs dfsadmin -report
docker exec "$RM" yarn node -list
```

Open the Web UIs in a browser (great for your demo video!):
- **HDFS NameNode:** `http://<SERVER_IP>:9870` (Live Nodes should show 2 DataNodes on different hosts)
- **YARN ResourceManager:** `http://<SERVER_IP>:8088` (Active Nodes should list the NodeManagers)
- **YARN History Server:** `http://<SERVER_IP>:8188`

---

## 5. Run Benchmarks

Run `benchmark.py` **on the Ubuntu Server (Manager)** with `--backend swarm`:

### Quick verification (50 MB, 1 and 2 workers, 1 warm-up + 2 measured runs)
```bash
python3 -u benchmark.py --backend swarm --quick --tag swarm_quick
```

### Full light workload benchmark (1, 2, 4 workers; 5 runs + 1 warm-up)
```bash
python3 -u benchmark.py \
  --backend swarm \
  --sizes 50 200 500 1024 \
  --workers 1 2 4 \
  --runs 5 --warmup 1 \
  --split-mb 32 --reduces auto \
  --workload light \
  --output-dir results/swarm \
  --tag swarm_light
```

*(If you renamed the stack from `hadoop`, pass `--stack <name>`.)*

`results/swarm/environment_specs.md` will automatically include the `## Docker Swarm Cluster Nodes` table listing every joined machine.

### Tear down the stack
```bash
docker stack rm hadoop
```

---

## 6. Troubleshooting

- **`datanode2` or `nodemanager1` stays `Pending`:** Both require `node.role == worker`. Check `docker node ls` to confirm at least one worker machine has joined with Status `Ready` and Availability `Active`.
- **Services start on different machines but HDFS/YARN cannot connect or shuffle hangs:** UDP port `4789` (VXLAN) is likely blocked by a host firewall or the university LAN. Check `ufw`/`firewalld` rules or switch to **Tailscale** (Option B above, with MTU `1200`).
- **Inspect logs for any Swarm service:**
  ```bash
  docker service logs hadoop_namenode --tail 50
  docker service logs hadoop_resourcemanager --tail 50
  docker service logs hadoop_nodemanager1 --tail 50
  ```
- **Force reschedule after fixing a node/network issue:**
  ```bash
  docker service update --force hadoop_nodemanager1
  ```
- **Verify `benchmark.py` sees the manager container:** Always run `benchmark.py --backend swarm` on the **manager** node where `hadoop_namenode` and `hadoop_resourcemanager` run.
