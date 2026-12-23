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
import os
import re
import sys
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from text_processing import process_line_heavy

WORD_RE = re.compile(r"[a-z]+")


def count_words(input_path, output_path=None, workload="light"):
    t0 = time.time()
    counts = collections.Counter()
    update = counts.update
    findall = WORD_RE.findall

    with open(input_path, "r", encoding="utf-8", errors="ignore") as f:
        if workload == "heavy":
            for line in f:
                update(process_line_heavy(line))
        else:
            for line in f:
                update(findall(line.lower()))

    if output_path:
        with open(output_path, "w", encoding="utf-8") as out:
            for word in sorted(counts):
                out.write("{}\t{}\n".format(word, counts[word]))

    elapsed = time.time() - t0
    return counts, elapsed


def main():
    parser = argparse.ArgumentParser(description="Standalone single-process Python word count baseline.")
    parser.add_argument("input_file", help="Input text file path")
    parser.add_argument("output_file", nargs="?", default=None, help="Optional sorted output TSV path")
    parser.add_argument(
        "--workload",
        choices=["light", "heavy"],
        default="light",
        help="Text-processing workload: 'light' (default word count) or 'heavy' (stop-words + stemming)",
    )
    args = parser.parse_args()

    counts, elapsed = count_words(args.input_file, args.output_file, workload=args.workload)
    total_words = sum(counts.values())
    print("WORKLOAD={}".format(args.workload))
    print("ELAPSED_SEC={:.3f}".format(elapsed))
    print("UNIQUE_WORDS={}".format(len(counts)))
    print("TOTAL_WORDS={}".format(total_words))
    top20 = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:20]
    print("TOP10=" + ", ".join("{}:{}".format(w, c) for w, c in top20[:10]))
    print("TOP20=" + ", ".join("{}:{}".format(w, c) for w, c in top20))


if __name__ == "__main__":
    main()
