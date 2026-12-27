import random

import pytest

from editdist import closest_matches, damerau_levenshtein, levenshtein, levenshtein_banded


def test_known_distances():
    assert levenshtein("kitten", "sitting") == 3
    assert levenshtein("", "abc") == 3
    assert levenshtein("abc", "") == 3
    assert levenshtein("abc", "abc") == 0
    assert levenshtein("flaw", "lawn") == 2


def test_symmetry():
    rng = random.Random(0)
    for _ in range(50):
        a = "".join(rng.choice("abcd") for _ in range(rng.randrange(0, 8)))
        b = "".join(rng.choice("abcd") for _ in range(rng.randrange(0, 8)))
        assert levenshtein(a, b) == levenshtein(b, a)


def test_weighted_costs():
    assert levenshtein("abc", "ab", insert=1, delete=1) == 1
    assert levenshtein("abc", "ab", insert=5, delete=1) == 1
    assert levenshtein("", "ab", insert=3) == 6
    with pytest.raises(ValueError):
        levenshtein("a", "b", substitute=-1)


def test_transposition_is_one_edit():
    assert damerau_levenshtein("ab", "ba") == 1
    assert levenshtein("ab", "ba") == 2
    assert damerau_levenshtein("ca", "abc") == 3       # the restricted variant cannot do this in 2; the unrestricted distance is 2
    assert damerau_levenshtein("kitten", "sitting") == 3
    assert levenshtein("ca", "abc") == 3


def test_banded_agrees_with_full():
    rng = random.Random(1)
    for _ in range(80):
        a = "".join(rng.choice("abcd") for _ in range(rng.randrange(0, 12)))
        b = "".join(rng.choice("abcd") for _ in range(rng.randrange(0, 12)))
        full = levenshtein(a, b)
        for limit in (0, 1, 2, 3, 5):
            banded = levenshtein_banded(a, b, limit)
            if full <= limit:
                assert banded == full
            else:
                assert banded == limit + 1


def test_banded_gives_up_early():
    a = "a" * 200
    b = "b" * 200
    assert levenshtein_banded(a, b, 2) == 3


def test_closest_matches_ranking():
    vocabulary = ["kitten", "sitting", "mitten", "kitchen", "written"]
    hits = closest_matches("kitten", vocabulary, max_distance=2, limit=3)
    assert hits[0] == (0, "kitten")
    assert ("mitten", ) == (hits[1][1], )
    assert all(distance <= 2 for distance, _ in hits)
    assert closest_matches("zzzz", vocabulary, max_distance=1) == []


def test_validation():
    with pytest.raises(ValueError):
        levenshtein_banded("a", "b", -1)
    with pytest.raises(ValueError):
        closest_matches("a", ["b"], max_distance=-1)
    with pytest.raises(ValueError):
        closest_matches("a", ["b"], limit=0)
