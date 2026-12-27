# edit-distance-algorithms

Levenshtein distance with two rows of memory, optimal string alignment for the transposition case, and a
banded variant that only fills the strip within `max_distance` of the diagonal and gives up as soon as a
whole row is out of reach. The banded version is the one a spell checker needs: it only cares about words
within a couple of edits and must not pay for the full table to learn that.

## Layout

```
editdist/core.py       levenshtein, damerau_levenshtein (optimal string alignment), levenshtein_banded,
                       closest_matches
tests/test_core.py     known distances, symmetry, weighted costs, banded against full, ranking, errors
demo.py                pair table, full against banded on 1200 characters, spell suggestions
```

## Run it

```
python3 -m pytest -q
python3 demo.py
```

## Real output

```
pair distances
  a        b         levenshtein  with transpositions
  kitten   sitting             3                    3
  flaw     lawn                2                    2
  ab       ba                  2                    1
  CA       ABC                 3                    3
           abc                 3                    3
  abc      abc                 0                    0

1200 x 1200 characters, 3 substitutions apart
  full table  distance 3  0.208 s
  banded d<=3 distance 3  0.0028 s
  speedup 74x
  banded on a hopeless pair 0.0000 s (gives up on the first rows)

suggestions at distance 2
  kiten      kitten (1), kitchen (2), listen (2)
  sittng     sitting (1)
  lstening   listening (1)
  zzzz       none
```

Tests:

```
........                                                                 [100%]
8 passed in 0.01s
```

## What the numbers say

- On two 1200-character strings three substitutions apart, the full table takes 0.208 s and the banded
  version with `max_distance=3` takes 0.0028 s, about 74x faster, and they return the same distance.
- The banded version on a pair that cannot match within the band returns immediately: it abandons the
  table as soon as a row has no cell inside `max_distance`.
- Transpositions show up where they should: `ab` to `ba` costs 1 with transpositions and 2 without.
- `CA` to `ABC` costs 3 even with transpositions, because this is the restricted variant (optimal string
  alignment), which never edits a substring twice. The unrestricted Damerau distance is 2. That is a real
  difference in behaviour, not a bug, and the README says so rather than implying it is the full distance.

## Limits

- Everything is character based. No token or word level distances, and no Unicode normalisation, so
  composed and decomposed forms of the same character are edits apart.
- `damerau_levenshtein` is O(n*m) memory; only the plain Levenshtein uses two rows.
- The banded function is Levenshtein only: it has no transposition step, and it reports `max_distance + 1`
  rather than the true distance when the answer is outside the band.
- `closest_matches` is a linear scan over the vocabulary. A BK-tree would be the next step, and there is
  one in a different repository of mine, not here.
- One bug worth naming: the first banded implementation returned "too far" for an empty second string even
  when the distance was inside the band, because the empty band left the row minimum at the sentinel and
  the early exit fired. `test_banded_agrees_with_full` caught it across 80 random pairs and five band
  widths; the fix seeds the row minimum from the first column.
