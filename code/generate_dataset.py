#!/usr/bin/env python3
"""Generate realistic, reproducible text datasets of exact target sizes (in MB)."""
import argparse
import os
import random
import time

# Diverse vocabulary spanning cloud/parallel computing and general English prose
COMMON_WORDS = [
    "the", "of", "and", "to", "in", "a", "is", "for", "that", "on", "with", "as",
    "by", "from", "at", "this", "it", "be", "are", "an", "or", "which", "can", "we",
]

DOMAIN_WORDS = [
    "hadoop", "mapreduce", "docker", "container", "cluster", "distributed", "parallel",
    "computing", "cloud", "namenode", "datanode", "yarn", "resourcemanager", "nodemanager",
    "hdfs", "storage", "block", "replication", "partition", "shuffle", "sort", "combiner",
    "mapper", "reducer", "streaming", "python", "throughput", "latency", "scalability",
    "speedup", "efficiency", "workload", "benchmark", "performance", "dataset", "pipeline",
    "network", "memory", "processor", "virtualization", "orchestration", "microservice",
    "analytics", "processing", "architecture", "fault", "tolerance", "availability",
    "scheduling", "execution", "resource", "allocation", "synchronization", "overhead",
    "bandwidth", "computation", "framework", "infrastructure", "platform", "service",
    "system", "data", "large", "scale", "node", "worker", "master", "task", "job",
    "input", "output", "file", "record", "key", "value", "stream", "buffer", "cache",
    "disk", "server", "machine", "virtual", "private", "public", "hybrid", "elastic",
    "metrics", "monitoring", "logging", "analysis", "experiment", "result", "report",
    "university", "research", "engineering", "science", "software", "algorithm", "model",
]

PUNCTUATION = ["", "", "", "", "", ",", ",", ".", ".", ";"]


def build_sentence_pool(rng, count=2000):
    """Pre-generate a pool of varied sentences with Zipf-like word frequencies."""
    pool = []
    for _ in range(count):
        length = rng.randint(12, 28)
        words = []
        for i in range(length):
            if rng.random() < 0.42:
                w = rng.choice(COMMON_WORDS)
            else:
                # Skew toward earlier domain words for realistic frequency distribution
                idx = int((rng.random() ** 1.6) * len(DOMAIN_WORDS))
                w = DOMAIN_WORDS[min(idx, len(DOMAIN_WORDS) - 1)]
            if i == 0:
                w = w.capitalize()
            else:
                w = w + rng.choice(PUNCTUATION)
            words.append(w)
        pool.append(" ".join(words) + ".\n")
    return pool


def generate_file(output_path, target_mb, seed=435):
    target_bytes = target_mb * 1024 * 1024
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    rng = random.Random(seed + target_mb)
    pool = build_sentence_pool(rng, count=2500)

    # Assemble 1 MB chunks by randomly sampling lines from the pool
    t0 = time.time()
    written = 0
    chunk_target = 1024 * 1024
    with open(output_path, "wb") as f:
        while written < target_bytes:
            buf = []
            buf_len = 0
            need = min(chunk_target, target_bytes - written)
            while buf_len < need:
                line = rng.choice(pool)
                buf.append(line)
                buf_len += len(line)
            data = "".join(buf).encode("utf-8")
            if written + len(data) > target_bytes:
                # Trim cleanly on a newline boundary near the target size
                cutoff = data.rfind(b"\n", 0, target_bytes - written)
                if cutoff > 0:
                    data = data[: cutoff + 1]
                else:
                    data = data[: target_bytes - written]
            f.write(data)
            written += len(data)
            if len(data) < need:
                break

    elapsed = time.time() - t0
    actual_mb = os.path.getsize(output_path) / (1024.0 * 1024.0)
    print("Generated {} ({:.2f} MB) in {:.2f}s".format(output_path, actual_mb, elapsed))


def main():
    parser = argparse.ArgumentParser(description="Generate large text datasets for Hadoop Word Count.")
    parser.add_argument(
        "--sizes",
        nargs="+",
        type=int,
        default=[50, 200, 500],
        help="Target dataset sizes in MB (default: 50 200 500)",
    )
    parser.add_argument(
        "--output-dir",
        default="data",
        help="Directory to store generated datasets (default: data)",
    )
    parser.add_argument("--seed", type=int, default=435, help="Random seed for reproducibility")
    args = parser.parse_args()

    for size_mb in args.sizes:
        out_path = os.path.join(args.output_dir, "text_{}mb.txt".format(size_mb))
        generate_file(out_path, size_mb, seed=args.seed)


if __name__ == "__main__":
    main()
