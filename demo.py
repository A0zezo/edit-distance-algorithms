"""Distances for a few pairs, then full against banded on long strings, then a spell-check pass."""
import random
import time

from editdist import closest_matches, damerau_levenshtein, levenshtein, levenshtein_banded

pairs = [("kitten", "sitting"), ("flaw", "lawn"), ("ab", "ba"), ("CA", "ABC"), ("", "abc"), ("abc", "abc")]
print("pair distances")
print(f"  {'a':<8} {'b':<8} {'levenshtein':>12} {'with transpositions':>20}")
for a, b in pairs:
    print(f"  {a:<8} {b:<8} {levenshtein(a, b):>12} {damerau_levenshtein(a, b):>20}")

rng = random.Random(0)
long_a = "".join(rng.choice("abcdefgh") for _ in range(1200))
long_b = list(long_a)
for position in (100, 400, 800):
    long_b[position] = "z" if long_b[position] != "z" else "y"
long_b = "".join(long_b)

start = time.perf_counter()
full = levenshtein(long_a, long_b)
full_seconds = time.perf_counter() - start
start = time.perf_counter()
banded = levenshtein_banded(long_a, long_b, 3)
banded_seconds = time.perf_counter() - start
print()
print("1200 x 1200 characters, 3 substitutions apart")
print(f"  full table  distance {full}  {full_seconds:.3f} s")
print(f"  banded d<=3 distance {banded}  {banded_seconds:.4f} s")
print(f"  speedup {full_seconds / banded_seconds:.0f}x")

start = time.perf_counter()
levenshtein_banded(long_a, "b" * 1200, 3)
print(f"  banded on a hopeless pair {time.perf_counter() - start:.4f} s (gives up on the first rows)")

vocabulary = ["kitten", "sitting", "mitten", "kitchen", "written", "listen", "listening", "smitten"]
print()
print("suggestions at distance 2")
for word in ("kiten", "sittng", "lstening", "zzzz"):
    hits = closest_matches(word, vocabulary, max_distance=2, limit=3)
    shown = ", ".join(f"{candidate} ({distance})" for distance, candidate in hits) or "none"
    print(f"  {word:<10} {shown}")
