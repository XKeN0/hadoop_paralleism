#!/usr/bin/env python3
"""
Collect and log host, Docker, and Hadoop deployment environment specifications.

Writes a clean Markdown report (default: results/v2/environment_specs.md) so the
assignment report can cite exact hardware and software versions accurately.
"""
import argparse
import datetime
import json
import os
import platform
import subprocess
import sys
from pathlib import Path


def run_text(cmd):
    """Run a command and return stripped stdout, or empty string on failure."""
    try:
        res = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=20,
        )
        if res.returncode == 0:
            return res.stdout.strip()
    except Exception:
        pass
    return ""


def get_host_cpu_ram():
    """Detect host CPU model, physical/logical cores, and total RAM."""
    info = {
        "os": "{} {}".format(platform.system(), platform.release()),
        "cpu_model": platform.processor() or "Unknown",
        "physical_cores": None,
        "logical_cores": os.cpu_count() or 0,
        "ram_gb": None,
    }

    if platform.system() == "Windows":
        # Query Windows CIM via PowerShell for exact CPU and physical memory
        ps_cmd = (
            "$c = Get-CimInstance Win32_Processor | Select-Object -First 1; "
            "$m = (Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory; "
            "@{name=$c.Name; cores=$c.NumberOfCores; logical=$c.NumberOfLogicalProcessors; ram=$m} | ConvertTo-Json -Compress"
        )
        raw = run_text(["powershell", "-NoProfile", "-Command", ps_cmd])
        if raw:
            try:
                data = json.loads(raw)
                info["cpu_model"] = str(data.get("name", info["cpu_model"])).strip()
                info["physical_cores"] = int(data["cores"]) if data.get("cores") else None
                info["logical_cores"] = int(data["logical"]) if data.get("logical") else info["logical_cores"]
                if data.get("ram"):
                    info["ram_gb"] = round(int(data["ram"]) / (1024.0 ** 3), 2)
            except Exception:
                pass
    else:
        # Linux / macOS fallback
        nproc = run_text(["nproc"])
        if nproc.isdigit():
            info["logical_cores"] = int(nproc)
        meminfo = Path("/proc/meminfo")
        if meminfo.exists():
            for line in meminfo.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.startswith("MemTotal:"):
                    kb = int(line.split()[1])
                    info["ram_gb"] = round(kb / (1024.0 ** 2), 2)
                    break

    return info


def get_docker_info():
    """Query Docker Engine version and VM CPU/RAM limits."""
    raw = run_text([
        "docker",
        "info",
        "--format",
        "{{.ServerVersion}}|{{.NCPU}}|{{.MemTotal}}|{{.OperatingSystem}}",
    ])
    info = {
        "docker_version": "Unavailable",
        "docker_cpus": None,
        "docker_ram_gb": None,
        "docker_os": "Unavailable",
    }
    if raw and "|" in raw:
        parts = raw.splitlines()[-1].split("|")
        if len(parts) == 4:
            info["docker_version"] = parts[0].strip()
            info["docker_cpus"] = int(parts[1]) if parts[1].strip().isdigit() else None
            if parts[2].strip().isdigit():
                info["docker_ram_gb"] = round(int(parts[2].strip()) / (1024.0 ** 3), 2)
            info["docker_os"] = parts[3].strip()
    return info


def resolve_container(service_name, backend="compose", stack="hadoop"):
    """Return the container name (compose) or running container ID (swarm) for a service."""
    if backend != "swarm":
        return service_name
    raw = run_text([
        "docker",
        "ps",
        "-q",
        "-f",
        "label=com.docker.swarm.service.name={}_{}".format(stack, service_name),
        "-f",
        "status=running",
    ])
    ids = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    return ids[0] if ids else ""


def get_swarm_nodes():
    """Return a list of nodes in the Docker Swarm cluster, or empty list if unavailable."""
    raw = run_text([
        "docker",
        "node",
        "ls",
        "--format",
        "{{.Hostname}}|{{.Status}}|{{.Availability}}|{{.ManagerStatus}}",
    ])
    nodes = []
    if not raw:
        return nodes
    for line in raw.splitlines():
        parts = line.split("|")
        if len(parts) == 4:
            manager_status = parts[3].strip()
            role = "Manager ({})".format(manager_status) if manager_status else "Worker"
            nodes.append({
                "hostname": parts[0].strip(),
                "status": parts[1].strip(),
                "availability": parts[2].strip(),
                "role": role,
            })
    return nodes


def get_hadoop_and_container_python(backend="compose", stack="hadoop"):
    """Query Hadoop version and Python version inside the namenode container."""
    nn = resolve_container("namenode", backend=backend, stack=stack)
    if not nn:
        return "Unavailable (namenode not running)", "Unavailable"

    hadoop_out = run_text(["docker", "exec", nn, "hadoop", "version"])
    hadoop_version = "Unavailable (namenode not running)"
    for line in hadoop_out.splitlines():
        if line.strip().startswith("Hadoop "):
            hadoop_version = line.strip()
            break

    py_out = run_text(["docker", "exec", nn, "python3", "--version"])
    container_python = py_out.splitlines()[-1].strip() if py_out else "Unavailable"
    return hadoop_version, container_python


def collect_specs(backend="compose", stack="hadoop"):
    """Gather all host, Docker, Swarm, and Hadoop specs into one dictionary."""
    host = get_host_cpu_ram()
    docker = get_docker_info()
    hadoop_version, container_python = get_hadoop_and_container_python(backend=backend, stack=stack)
    swarm_nodes = get_swarm_nodes() if backend == "swarm" else []
    return {
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "backend": backend,
        "stack": stack,
        "host": host,
        "docker": docker,
        "swarm_nodes": swarm_nodes,
        "hadoop_version": hadoop_version,
        "host_python": platform.python_version(),
        "container_python": container_python,
    }


def write_specs_report(
    out_path,
    specs=None,
    backend="compose",
    stack="hadoop",
    standalone_procs=None,
    standalone_mem=None,
):
    """Render environment specs as a Markdown table and write to out_path."""
    if specs is None:
        specs = collect_specs(backend=backend, stack=stack)

    host = specs["host"]
    docker = specs["docker"]
    eff_backend = specs.get("backend", backend)
    eff_stack = specs.get("stack", stack)
    swarm_nodes = specs.get("swarm_nodes", [])
    cores_str = (
        "{} physical / {} logical".format(host["physical_cores"], host["logical_cores"])
        if host["physical_cores"]
        else "{} logical".format(host["logical_cores"])
    )
    ram_str = "{:.2f} GiB".format(host["ram_gb"]) if host["ram_gb"] else "Unknown"
    d_cpu_str = str(docker["docker_cpus"]) if docker["docker_cpus"] else "Unknown"
    d_ram_str = "{:.2f} GiB".format(docker["docker_ram_gb"]) if docker["docker_ram_gb"] else "Unknown"

    deployment_mode = (
        "Docker Swarm (stack: `{}`)".format(eff_stack)
        if eff_backend == "swarm"
        else "Docker Compose (single host)"
    )

    # Evaluate whether 8 NodeManagers fit safely inside the Docker VM
    can_8w = (
        docker["docker_ram_gb"] is not None
        and docker["docker_ram_gb"] >= 14.0
        and (host["physical_cores"] or 0) >= 8
    )
    if eff_backend == "swarm" and swarm_nodes:
        worker_note = "Multi-machine Docker Swarm across {} physical/virtual node(s).".format(len(swarm_nodes))
    elif can_8w:
        worker_note = "1, 2, 4, and 8 workers supported."
    else:
        worker_note = (
            "Maximum tested: **4 NodeManagers** (8 workers skipped: Docker VM has {} RAM "
            "and host has {} CPU cores; 8 NodeManagers + 5 master/storage containers would "
            "exceed Docker memory limits and heavily oversubscribe physical cores)."
        ).format(d_ram_str, cores_str)

    nm_pool_str = (
        "2048 MB RAM, 4 vcores (container limit: 2560 MB, 4.0 CPUs)"
        if eff_backend == "swarm"
        else "1024 MB RAM, 2 vcores (container limit: 1536 MB, 2.0 CPUs)"
    )
    eff_sa_procs = standalone_procs if standalone_procs else (4 if eff_backend == "swarm" else 2)
    eff_sa_mem = standalone_mem if standalone_mem else ("2560m" if eff_backend == "swarm" else "1536m")
    sa_spec_str = "{} processes (container limit: {}, {}.0 CPUs)".format(
        eff_sa_procs, eff_sa_mem, eff_sa_procs
    )

    lines = [
        "# Deployment Environment Specifications",
        "",
        "Generated: `{}`".format(specs["timestamp"]),
        "",
        "| Component | Specification |",
        "|---|---|",
        "| Deployment Mode | {} |".format(deployment_mode),
        "| Host Operating System | {} |".format(host["os"]),
        "| Host CPU | {} ({}) |".format(host["cpu_model"], cores_str),
        "| Host Physical RAM | {} |".format(ram_str),
        "| Docker Version | {} ({}) |".format(docker["docker_version"], docker["docker_os"]),
        "| Docker VM Allocated Resources | {} vCPUs, {} RAM |".format(d_cpu_str, d_ram_str),
        "| Apache Hadoop Version | {} |".format(specs["hadoop_version"]),
        "| Container Python Version | {} |".format(specs["container_python"]),
        "| Host Python Version | Python {} |".format(specs["host_python"]),
        "| YARN NodeManager Pool (per worker) | {} |".format(nm_pool_str),
        "| Standalone Baseline (1-Node Spec) | {} |".format(sa_spec_str),
        "| Cluster Scaling Ceiling | {} |".format(worker_note),
        "",
    ]

    if eff_backend == "swarm" or swarm_nodes:
        lines.extend([
            "## Docker Swarm Cluster Nodes",
            "",
        ])
        if swarm_nodes:
            lines.extend([
                "| Hostname | Role | Status | Availability |",
                "|---|---|---|---|",
            ])
            for node in swarm_nodes:
                lines.append(
                    "| `{}` | {} | {} | {} |".format(
                        node["hostname"], node["role"], node["status"], node["availability"]
                    )
                )
        else:
            lines.append("No Swarm nodes detected (run from the Swarm manager node).")
        lines.append("")

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


def main():
    parser = argparse.ArgumentParser(description="Log host, Docker, and Hadoop environment specs.")
    parser.add_argument(
        "--output",
        default="results/v2/environment_specs.md",
        help="Path to write environment specs Markdown file",
    )
    parser.add_argument(
        "--backend",
        choices=["compose", "swarm"],
        default="compose",
        help="Deployment backend: 'compose' or 'swarm'",
    )
    parser.add_argument(
        "--stack",
        default="hadoop",
        help="Docker Swarm stack name (used when --backend swarm; default: hadoop)",
    )
    args = parser.parse_args()
    out_path = write_specs_report(args.output, backend=args.backend, stack=args.stack)
    print("Saved environment specs to {}".format(out_path))
    print(out_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
