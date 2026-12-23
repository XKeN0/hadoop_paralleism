#!/usr/bin/env python3
"""
Standalone single-process Python word count baseline.

Supports two workloads matching the Hadoop Streaming mappers:
  - light (default): lowercase [a-z]+ word count matching mapper.py + reducer.py
  - heavy: regex tokenizing, lowercasing, stop-word removal, and stemming
           matching mapper_heavy.py + reducer.py
"""
import argparse
import collections
import multiprocessing
import os
import re
import sys
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from text_processing import process_line_heavy

WORD_RE = re.compile(r"[a-z]+")


def _compute_chunk_boundaries(input_path, num_chunks):
    """Split input_path into up to num_chunks non-overlapping newline-aligned byte ranges."""
    file_size = os.path.getsize(input_path)
    if file_size == 0:
        return []
    if num_chunks <= 1 or file_size <= num_chunks:
        return [(0, file_size)]

    chunk_size = file_size // num_chunks
    boundaries = []
    with open(input_path, "rb") as f:
        start = 0
        for i in range(1, num_chunks):
            target = i * chunk_size
            if target <= start:
                continue
            if target >= file_size:
                break
            f.seek(target)
            # Advance to end of the current line so no line is split across chunks
            f.readline()
            end = f.tell()
            if end > start:
                boundaries.append((start, min(end, file_size)))
                start = end
            if start >= file_size:
                break
        if start < file_size:
            boundaries.append((start, file_size))
    return boundaries


def _count_chunk(args):
    """Count words in a single newline-aligned byte range [start, end) of input_path."""
    input_path, start, end, workload = args
    counts = collections.Counter()
    update = counts.update
    findall = WORD_RE.findall
    remaining = end - start
    if remaining <= 0:
        return counts

    with open(input_path, "rb") as f:
        f.seek(start)
        if workload == "heavy":
            while remaining > 0:
                raw = f.readline()
                if not raw:
                    break
                remaining -= len(raw)
                update(process_line_heavy(raw.decode("utf-8", "ignore")))
        else:
            while remaining > 0:
                raw = f.readline()
                if not raw:
                    break
                remaining -= len(raw)
                update(findall(raw.decode("utf-8", "ignore").lower()))
    return counts


def count_words(input_path, output_path=None, workload="light", procs=1):
    t0 = time.time()
    counts = collections.Counter()

    if procs <= 1:
        update = counts.update
        findall = WORD_RE.findall
        with open(input_path, "r", encoding="utf-8", errors="ignore") as f:
            if workload == "heavy":
                for line in f:
                    update(process_line_heavy(line))
            else:
                for line in f:
                    update(findall(line.lower()))
    else:
        chunks = _compute_chunk_boundaries(input_path, procs)
        if len(chunks) == 1:
            counts = _count_chunk((input_path, chunks[0][0], chunks[0][1], workload))
        elif len(chunks) > 1:
            tasks = [(input_path, start, end, workload) for start, end in chunks]
            pool = multiprocessing.Pool(processes=len(chunks))
            try:
                for part in pool.map(_count_chunk, tasks):
                    counts.update(part)
            finally:
                pool.close()
                pool.join()

    if output_path:
        with open(output_path, "w", encoding="utf-8") as out:
            for word in sorted(counts):
                out.write("{}\t{}\n".format(word, counts[word]))

    elapsed = time.time() - t0
    return counts, elapsed


def main():
    parser = argparse.ArgumentParser(description="Standalone Python word count baseline.")
    parser.add_argument("input_file", help="Input text file path")
    parser.add_argument("output_file", nargs="?", default=None, help="Optional sorted output TSV path")
    parser.add_argument(
        "--workload",
        choices=["light", "heavy"],
        default="light",
        help="Text-processing workload: 'light' (default word count) or 'heavy' (stop-words + stemming)",
    )
    parser.add_argument(
        "--procs",
        type=int,
        default=1,
        help="Number of worker processes (default: 1)",
    )
    args = parser.parse_args()

    counts, elapsed = count_words(
        args.input_file, args.output_file, workload=args.workload, procs=args.procs
    )
    total_words = sum(counts.values())
    print("WORKLOAD={}".format(args.workload))
    print("PROCS={}".format(args.procs))
    print("ELAPSED_SEC={:.3f}".format(elapsed))
    print("UNIQUE_WORDS={}".format(len(counts)))
    print("TOTAL_WORDS={}".format(total_words))
    top20 = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:20]
    print("TOP10=" + ", ".join("{}:{}".format(w, c) for w, c in top20[:10]))
    print("TOP20=" + ", ".join("{}:{}".format(w, c) for w, c in top20))


if __name__ == "__main__":
    main()
