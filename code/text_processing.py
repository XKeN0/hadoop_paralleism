#!/usr/bin/env python3
"""
Shared text-processing pipeline for the heavier NLP word-count workload.

Used by BOTH standalone_wordcount.py and mapper_heavy.py so that standalone
and Hadoop MapReduce produce identical, byte-for-byte verifiable word counts.
Compatible with Python 3.5+ (no f-strings or variable type annotations).
"""
import re

# Regex matching alphabetic words (including contractions like don't / cloud's)
HEAVY_TOKEN_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
VOWEL_RE = re.compile(r"[aeiou]")

# Common English stop words removed in the heavy workload
STOP_WORDS = frozenset([
    "a", "about", "after", "again", "all", "also", "an", "and", "any", "are",
    "as", "at", "back", "be", "because", "been", "being", "between", "but", "by",
    "can", "come", "could", "day", "did", "do", "does", "down", "each", "even",
    "first", "for", "from", "further", "get", "give", "go", "had", "has", "have",
    "he", "her", "here", "him", "his", "how", "i", "if", "in", "into", "is",
    "it", "its", "just", "know", "like", "look", "make", "me", "more", "most",
    "much", "my", "new", "no", "not", "now", "of", "off", "on", "once", "only",
    "or", "other", "our", "out", "over", "own", "same", "see", "she", "should",
    "so", "some", "such", "take", "than", "that", "the", "their", "them", "then",
    "there", "these", "they", "think", "this", "through", "time", "to", "too",
    "two", "under", "up", "use", "very", "want", "was", "way", "we", "well",
    "were", "what", "when", "where", "which", "who", "why", "will", "with",
    "work", "would", "year", "you", "your",
])

# Ordered (suffix, replacement, min_stem_length) rules for deterministic stemming
DERIVATIONAL_RULES = (
    ("ational", "ate", 3),
    ("tional", "tion", 3),
    ("ization", "ize", 3),
    ("iveness", "ive", 3),
    ("fulness", "ful", 3),
    ("ousness", "ous", 3),
    ("ation", "ate", 3),
    ("ator", "ate", 3),
    ("alism", "al", 3),
    ("ment", "", 4),
    ("ness", "", 4),
    ("able", "", 4),
    ("ible", "", 4),
    ("less", "", 4),
    ("ize", "", 4),
    ("ive", "", 4),
    ("ing", "", 3),
    ("ed", "", 3),
    ("ly", "", 4),
    ("al", "", 4),
    ("ic", "", 4),
    ("er", "", 4),
    ("or", "", 4),
)


def stem_word(word):
    """
    Apply a deterministic, pure-Python Porter-style suffix stemmer.

    Steps:
      1. Strip possessive apostrophes and trailing punctuation.
      2. Reduce common English plurals (-sses, -ies, -s).
      3. Strip progressive/past suffixes (-ing, -ed) when the stem has a vowel,
         and collapse doubled trailing consonants (e.g. running -> run).
      4. Reduce longer derivational suffixes (-ation, -ment, -ness, -able, etc.).
    """
    if len(word) <= 3:
        return word

    # Step 1: Normalize plurals
    if word.endswith("sses") and len(word) > 5:
        word = word[:-2]
    elif word.endswith("ies") and len(word) > 4:
        word = word[:-3] + "y"
    elif word.endswith("s") and not word.endswith(("ss", "us", "is")) and len(word) > 3:
        word = word[:-1]

    # Step 2: Handle -ing and -ed with vowel check and double-consonant fix
    for suf in ("ing", "ed"):
        if word.endswith(suf) and len(word) - len(suf) >= 3:
            stem = word[:-len(suf)]
            if VOWEL_RE.search(stem):
                word = stem
                if len(word) >= 4 and word[-1] == word[-2] and word[-1] not in "lsz":
                    word = word[:-1]
                break

    # Step 3: Reduce derivational suffixes (single longest match)
    for suf, repl, min_len in DERIVATIONAL_RULES:
        if word.endswith(suf) and len(word) - len(suf) >= min_len:
            candidate = word[:-len(suf)] + repl
            if VOWEL_RE.search(candidate):
                word = candidate
                break

    return word


def process_line_heavy(line):
    """
    Tokenize one line with regex, lowercase, drop stop words, and stem each word.

    Returns a list of cleaned, stemmed tokens ready for counting.
    """
    tokens = []
    for raw in HEAVY_TOKEN_RE.findall(line):
        word = raw.lower()
        if "'" in word:
            word = word.split("'", 1)[0]
        if len(word) < 2 or word in STOP_WORDS:
            continue
        stemmed = stem_word(word)
        if len(stemmed) >= 2 and stemmed not in STOP_WORDS:
            tokens.append(stemmed)
    return tokens
