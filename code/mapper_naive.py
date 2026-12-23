#!/usr/bin/env python3
"""Naive Hadoop Streaming mapper: emits (word, 1) for every token."""
import re
import sys

WORD_RE = re.compile(r"[a-z]+")


def main():
    write = sys.stdout.write
    findall = WORD_RE.findall
    for line in sys.stdin:
        for word in findall(line.lower()):
            write("{}\t1\n".format(word))


if __name__ == "__main__":
    main()
