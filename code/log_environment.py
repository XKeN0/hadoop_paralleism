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


def get_hadoop_and_container_python():
    """Query Hadoop version and Python version inside the namenode container."""
    hadoop_out = run_text(["docker", "exec", "namenode", "hadoop", "version"])
    hadoop_version = "Unavailable (namenode not running)"
    for line in hadoop_out.splitlines():
        if line.strip().startswith("Hadoop "):
            hadoop_version = line.strip()
            break

    py_out = run_text(["docker", "exec", "namenode", "python3", "--version"])
    container_python = py_out.splitlines()[-1].strip() if py_out else "Unavailable"
    return hadoop_version, container_python


def collect_specs():
    """Gather all host, Docker, and Hadoop specs into one dictionary."""
    host = get_host_cpu_ram()
    docker = get_docker_info()
    hadoop_version, container_python = get_hadoop_and_container_python()
    return {
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "host": host,
        "docker": docker,
        "hadoop_version": hadoop_version,
        "host_python": platform.python_version(),
        "container_python": container_python,
    }


def write_specs_report(out_path, specs=None):
    """Render environment specs as a Markdown table and write to out_path."""
    if specs is None:
        specs = collect_specs()

    host = specs["host"]
    docker = specs["docker"]
    cores_str = (
        "{} physical / {} logical".format(host["physical_cores"], host["logical_cores"])
        if host["physical_cores"]
        else "{} logical".format(host["logical_cores"])
    )
    ram_str = "{:.2f} GiB".format(host["ram_gb"]) if host["ram_gb"] else "Unknown"
    d_cpu_str = str(docker["docker_cpus"]) if docker["docker_cpus"] else "Unknown"
    d_ram_str = "{:.2f} GiB".format(docker["docker_ram_gb"]) if docker["docker_ram_gb"] else "Unknown"

    # Evaluate whether 8 NodeManagers fit safely inside the Docker VM
    can_8w = (
        docker["docker_ram_gb"] is not None
        and docker["docker_ram_gb"] >= 14.0
        and (host["physical_cores"] or 0) >= 8
    )
    worker_note = (
        "1, 2, 4, and 8 workers supported."
        if can_8w
        else (
            "Maximum tested: **4 NodeManagers** (8 workers skipped: Docker VM has {} RAM "
            "and host has {} CPU cores; 8 NodeManagers + 5 master/storage containers would "
            "exceed Docker memory limits and heavily oversubscribe physical cores)."
        ).format(d_ram_str, cores_str)
    )

    lines = [
        "# Deployment Environment Specifications",
        "",
        "Generated: `{}`".format(specs["timestamp"]),
        "",
        "| Component | Specification |",
        "|---|---|",
        "| Host Operating System | {} |".format(host["os"]),
        "| Host CPU | {} ({}) |".format(host["cpu_model"], cores_str),
        "| Host Physical RAM | {} |".format(ram_str),
        "| Docker Version | {} ({}) |".format(docker["docker_version"], docker["docker_os"]),
        "| Docker VM Allocated Resources | {} vCPUs, {} RAM |".format(d_cpu_str, d_ram_str),
        "| Apache Hadoop Version | {} |".format(specs["hadoop_version"]),
        "| Container Python Version | {} |".format(specs["container_python"]),
        "| Host Python Version | Python {} |".format(specs["host_python"]),
        "| YARN NodeManager Pool (per worker) | 1024 MB RAM, 2 vcores (container limit: 1536 MB, 2.0 CPUs) |",
        "| Cluster Scaling Ceiling | {} |".format(worker_note),
        "",
    ]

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
    args = parser.parse_args()
    out_path = write_specs_report(args.output)
    print("Saved environment specs to {}".format(out_path))
    print(out_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
