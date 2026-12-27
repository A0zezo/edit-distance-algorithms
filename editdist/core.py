"""Edit distance three ways: full Levenshtein, optimal string alignment, and a banded early exit.

The full table is O(len(a) * len(b)) time and O(min) memory with two rows. The banded version only
fills the diagonal strip within `max_distance` of the main diagonal and gives up as soon as a whole row
is out of reach, which is what a spell checker wants: it only cares about words within a couple of
edits, and it must not pay for the full table to find that out.
"""
from __future__ import annotations


def levenshtein(a: str, b: str, insert: int = 1, delete: int = 1, substitute: int = 1) -> int:
    if min(insert, delete, substitute) < 0:
        raise ValueError("costs must be non-negative")
    if a == b:
        return 0
    if not a:
        return len(b) * insert
    if not b:
        return len(a) * delete
    previous = [j * insert for j in range(len(b) + 1)]
    for i, char_a in enumerate(a, start=1):
        current = [i * delete]
        for j, char_b in enumerate(b, start=1):
            current.append(min(
                previous[j] + delete,
                current[j - 1] + insert,
                previous[j - 1] + (0 if char_a == char_b else substitute),
            ))
        previous = current
    return previous[-1]


def damerau_levenshtein(a: str, b: str) -> int:
    """Optimal string alignment: Levenshtein plus adjacent transpositions.

    This is the restricted variant, not the full Damerau distance: it never edits a substring twice,
    so "CA" to "ABC" comes out as 3 here where the unrestricted distance is 2.
    """
    rows, cols = len(a) + 1, len(b) + 1
    table = [[0] * cols for _ in range(rows)]
    for i in range(rows):
        table[i][0] = i
    for j in range(cols):
        table[0][j] = j
    for i in range(1, rows):
        for j in range(1, cols):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            value = min(table[i - 1][j] + 1, table[i][j - 1] + 1, table[i - 1][j - 1] + cost)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                value = min(value, table[i - 2][j - 2] + 1)
            table[i][j] = value
    return table[rows - 1][cols - 1]


def levenshtein_banded(a: str, b: str, max_distance: int) -> int:
    """The distance if it is at most max_distance, otherwise max_distance + 1."""
    if max_distance < 0:
        raise ValueError("max_distance must be non-negative")
    if abs(len(a) - len(b)) > max_distance:
        return max_distance + 1
    big = max_distance + 1
    previous = [big] * (len(b) + 1)
    for j in range(0, min(len(b), max_distance) + 1):
        previous[j] = j
    for i in range(1, len(a) + 1):
        current = [big] * (len(b) + 1)
        if i <= max_distance:
            current[0] = i
        row_min = current[0]      # an empty b leaves the band with no cells, and the answer lives here
        low = max(1, i - max_distance)
        high = min(len(b), i + max_distance)
        for j in range(low, high + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            value = min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + cost)
            if value > big:
                value = big
            current[j] = value
            if value < row_min:
                row_min = value
        if row_min >= big:
            return big
        previous = current
    result = previous[len(b)]
    return result if result <= max_distance else big


def closest_matches(word: str, vocabulary, max_distance: int = 2, limit: int = 3):
    """Vocabulary words within max_distance, nearest first, ties alphabetical."""
    if max_distance < 0:
        raise ValueError("max_distance must be non-negative")
    if limit < 1:
        raise ValueError("limit must be at least 1")
    hits = []
    for candidate in vocabulary:
        distance = levenshtein_banded(word, candidate, max_distance)
        if distance <= max_distance:
            hits.append((distance, candidate))
    hits.sort(key=lambda item: (item[0], item[1]))
    return hits[:limit]
