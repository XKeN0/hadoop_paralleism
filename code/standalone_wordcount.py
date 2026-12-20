#!/usr/bin/env python3
"""Standalone single-process Python word count baseline matching mapper.py + reducer.py."""
import collections
import re
import sys
import time

WORD_RE = re.compile(r"[a-z]+")


def count_words(input_path, output_path=None):
    t0 = time.time()
    counts = collections.Counter()
    with open(input_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            counts.update(WORD_RE.findall(line.lower()))
    if output_path:
        with open(output_path, "w", encoding="utf-8") as out:
            for word in sorted(counts):
                out.write("{}\t{}\n".format(word, counts[word]))
    elapsed = time.time() - t0
    return counts, elapsed


def main():
    if len(sys.argv) < 2:
        sys.stderr.write("Usage: python3 standalone_wordcount.py <input_file> [output_file]\n")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) >= 3 else None
    counts, elapsed = count_words(input_path, output_path)
    total_words = sum(counts.values())
    print("ELAPSED_SEC={:.3f}".format(elapsed))
    print("UNIQUE_WORDS={}".format(len(counts)))
    print("TOTAL_WORDS={}".format(total_words))
    top10 = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:10]
    print("TOP10=" + ", ".join("{}:{}".format(w, c) for w, c in top10))


if __name__ == "__main__":
    main()
