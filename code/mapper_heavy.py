#!/usr/bin/env python3
"""
Heavy NLP Hadoop Streaming mapper with in-mapper combining.

Performs regex tokenization, lowercasing, stop-word removal, and Porter-style
suffix stemming via text_processing.process_line_heavy(), then aggregates counts
locally before emitting (stem, count) pairs to stdout.
"""
import collections
import os
import sys

# Ensure text_processing.py (distributed via Hadoop -files or in /code) is importable
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
if "" not in sys.path:
    sys.path.insert(0, "")

from text_processing import process_line_heavy

# Flush local counts once this many distinct stems accumulate
FLUSH_THRESHOLD = 50000


def flush(counts):
    write = sys.stdout.write
    for word, count in counts.items():
        write("{}\t{}\n".format(word, count))
    counts.clear()


def main():
    counts = collections.Counter()
    update = counts.update

    for line in sys.stdin:
        update(process_line_heavy(line))
        if len(counts) >= FLUSH_THRESHOLD:
            flush(counts)

    if counts:
        flush(counts)


if __name__ == "__main__":
    main()
