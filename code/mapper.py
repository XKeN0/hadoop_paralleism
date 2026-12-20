#!/usr/bin/env python3
import re
import sys

WORD_RE = re.compile(r"[a-z]+")

for line in sys.stdin:
    for word in WORD_RE.findall(line.lower()):
        sys.stdout.write("{}\t1\n".format(word))
