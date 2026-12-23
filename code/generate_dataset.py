#!/usr/bin/env python3
"""
Generate realistic, reproducible text datasets of exact target sizes (in MB).

Supports two modes:
  1. Synthetic Zipfian corpus (default): generates sentences from a configurable
     alphabetic vocabulary (default 5,000 distinct words) spanning common English
     and cloud/distributed computing terminology so MapReduce shuffle/sort/reduce
     phases perform realistic multi-key work.
  2. Real corpus tiling (--source-file): samples/tiles lines from a real text
     file (e.g. Project Gutenberg or Wikipedia dump) to hit exact target MB sizes.
"""
import argparse
import os
import random
import time

COMMON_WORDS = [
    "the", "of", "and", "to", "in", "a", "is", "for", "that", "on", "with", "as",
    "by", "from", "at", "this", "it", "be", "are", "an", "or", "which", "can", "we",
    "was", "were", "have", "has", "had", "not", "but", "what", "all", "when", "out",
    "if", "about", "who", "get", "which", "go", "me", "make", "like", "time", "no",
    "just", "know", "take", "into", "year", "your", "some", "could", "them", "see",
    "other", "than", "then", "now", "look", "only", "come", "its", "over", "think",
    "also", "back", "after", "use", "two", "how", "our", "work", "first", "well",
    "way", "even", "new", "want", "because", "any", "these", "give", "day", "most",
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
    "kernel", "thread", "socket", "protocol", "packet", "router", "switch", "gateway",
    "replica", "shard", "index", "query", "schema", "table", "column", "vector", "matrix",
    "tensor", "graph", "queue", "stack", "heap", "tree", "hash", "bloom", "filter",
    "batch", "realtime", "checkpoint", "snapshot", "journal", "heartbeat", "quorum",
    "consensus", "leader", "follower", "broker", "topic", "consumer", "producer", "offset",
    "throughput", "utilization", "contention", "bottleneck", "locality", "speculative",
    "containerized", "stateless", "stateful", "immutable", "idempotent", "asynchronous",
    "synchronous", "deterministic", "reproducible", "empirical", "statistical", "variance",
]

PREFIXES = [
    "auto", "multi", "micro", "macro", "hyper", "super", "sub", "inter", "intra",
    "over", "under", "re", "pre", "post", "meta", "geo", "net", "sys", "dev", "ops",
    "cloud", "data", "edge", "core", "fast", "high", "low", "open", "flex", "smart",
    "uni", "bi", "tri", "poly", "omni", "sync", "async", "para", "iso", "proto",
]

STEMS = [
    "node", "task", "job", "pool", "mesh", "grid", "link", "pipe", "flow", "wave",
    "byte", "word", "line", "page", "chunk", "split", "slice", "frame", "block", "store",
    "cache", "index", "table", "queue", "stack", "graph", "route", "proxy", "agent", "daemon",
    "watch", "trace", "probe", "meter", "gauge", "count", "score", "grade", "rank", "scale",
    "shift", "merge", "join", "group", "sort", "scan", "seek", "read", "write", "flush",
    "load", "dump", "pack", "bind", "cast", "fold", "map", "reduce", "plan", "exec",
    "boot", "init", "halt", "sync", "lock", "wait", "wake", "fork", "spawn", "clone",
    "host", "port", "zone", "rack", "ring", "tier", "lane", "path", "tree", "leaf",
    "root", "seed", "salt", "hash", "sign", "cert", "auth", "role", "rule", "spec",
    "view", "form", "mode", "type", "kind", "name", "code", "text", "term", "unit",
]

SUFFIXES = [
    "", "s", "er", "or", "ed", "ing", "al", "ic", "ive", "ize",
    "able", "ment", "tion", "ness", "less", "wise", "ware", "base", "set", "map",
    "log", "hub", "box", "kit", "ops", "net", "sys", "api", "app", "lib",
]

PUNCTUATION = ["", "", "", "", "", ",", ",", ".", ".", ";"]


def build_vocabulary(target_size, rng):
    """Build a deterministic, purely alphabetic vocabulary of target_size unique words."""
    seen = set()
    vocab = []

    for w in COMMON_WORDS + DOMAIN_WORDS:
        if w not in seen:
            seen.add(w)
            vocab.append(w)

    if len(vocab) >= target_size:
        return vocab[:target_size]

    # Generate realistic alphabetic compound/inflected words deterministically
    candidates = []
    for p in PREFIXES:
        for s in STEMS:
            candidates.append(p + s)
    for s in STEMS:
        for suf in SUFFIXES:
            if suf:
                candidates.append(s + suf)
    for p in PREFIXES:
        for s in STEMS:
            for suf in SUFFIXES:
                if suf:
                    candidates.append(p + s + suf)

    rng.shuffle(candidates)
    for w in candidates:
        if w not in seen:
            seen.add(w)
            vocab.append(w)
            if len(vocab) >= target_size:
                break

    # Fallback if user asks for an even larger vocabulary than prefix*stem*suffix combinations
    alphabet = "abcdefghijklmnopqrstuvwxyz"
    idx = 0
    while len(vocab) < target_size:
        # Base-26 purely alphabetic token (e.g. tokenaaa, tokenaab, ...)
        n = idx
        chars = []
        for _ in range(5):
            chars.append(alphabet[n % 26])
            n //= 26
        w = "term" + "".join(reversed(chars))
        idx += 1
        if w not in seen:
            seen.add(w)
            vocab.append(w)

    return vocab


def build_sentence_pool(rng, vocab, count=6000):
    """Pre-generate a pool of varied sentences with Zipf-like word frequencies."""
    common_cutoff = min(len(COMMON_WORDS), len(vocab))
    tail_vocab = vocab[common_cutoff:] if len(vocab) > common_cutoff else vocab
    tail_len = len(tail_vocab)

    pool = []
    for _ in range(count):
        length = rng.randint(12, 28)
        words = []
        for i in range(length):
            r = rng.random()
            if r < 0.35:
                w = vocab[rng.randrange(common_cutoff)]
            else:
                # Power-law skew creates Zipf-like frequency distribution across the full vocabulary
                idx = int((rng.random() ** 2.2) * tail_len)
                w = tail_vocab[min(idx, tail_len - 1)]
            if i == 0:
                w = w.capitalize()
            else:
                w = w + rng.choice(PUNCTUATION)
            words.append(w)
        pool.append(" ".join(words) + ".\n")
    return pool


def load_source_pool(source_file):
    """Load non-empty lines from an external corpus file."""
    lines = []
    with open(source_file, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            stripped = line.strip()
            if stripped:
                lines.append(stripped + "\n")
    if not lines:
        raise ValueError("Source corpus file is empty: {}".format(source_file))
    return lines


def generate_file(output_path, target_mb, seed=435, vocab_size=5000, source_file=None):
    target_bytes = target_mb * 1024 * 1024
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    rng = random.Random(seed + target_mb)
    t0 = time.time()

    if source_file:
        pool = load_source_pool(source_file)
        mode_desc = "source={}".format(source_file)
    else:
        vocab = build_vocabulary(vocab_size, rng)
        pool_count = max(6000, min(20000, len(vocab) * 2))
        pool = build_sentence_pool(rng, vocab, count=pool_count)
        mode_desc = "vocab={}".format(len(vocab))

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
    print(
        "Generated {} ({:.2f} MB, {}) in {:.2f}s".format(
            output_path, actual_mb, mode_desc, elapsed
        )
    )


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
    parser.add_argument(
        "--vocab-size",
        type=int,
        default=5000,
        help="Number of distinct words in synthetic corpus (default: 5000)",
    )
    parser.add_argument(
        "--source-file",
        default=None,
        help="Optional real text file to sample/tile instead of synthetic generation",
    )
    parser.add_argument("--seed", type=int, default=435, help="Random seed for reproducibility")
    args = parser.parse_args()

    for size_mb in args.sizes:
        out_path = os.path.join(args.output_dir, "text_{}mb.txt".format(size_mb))
        generate_file(
            out_path,
            size_mb,
            seed=args.seed,
            vocab_size=args.vocab_size,
            source_file=args.source_file,
        )


if __name__ == "__main__":
    main()
