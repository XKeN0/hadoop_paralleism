#!/usr/bin/env python3
"""
In-mapper combining Hadoop Streaming mapper.

Aggregates word frequencies locally inside each map task using a bounded
collections.Counter before emitting (word, count) pairs to stdout. This
drastically reduces Python-to-Java Streaming IPC, sort, and network shuffle
overhead compared to emitting (word, 1) per token.
"""
import collections
import re
import sys

WORD_RE = re.compile(r"[a-z]+")
# Flush local counts once this many distinct keys accumulate to keep memory bounded
FLUSH_THRESHOLD = 50000


def flush(counts):
    write = sys.stdout.write
    for word, count in counts.items():
        write("{}\t{}\n".format(word, count))
    counts.clear()


def main():
    counts = collections.Counter()
    update = counts.update
    findall = WORD_RE.findall

    for line in sys.stdin:
        update(findall(line.lower()))
        if len(counts) >= FLUSH_THRESHOLD:
            flush(counts)

    if counts:
        flush(counts)


if __name__ == "__main__":
    main()
