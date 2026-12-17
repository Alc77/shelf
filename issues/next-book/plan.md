# next-book

## 1. My rule
1. Candidates are the books with status `to-read`. Ignore `reading` and `done`.
2. Pick the candidate with the oldest `added_at`.
3. If several share that exact `added_at`, pick the one whose title comes first alphabetically. Compare the whole title with `str.casefold()`; strip leading articles such as "A" or "The".
4. If title and `added_at` are both equal, pick the lowest id.

## 2. The alternative I rejected
1. Candidates are the books with status `to-read`. Ignore `reading` and `done`.
2. Pick the candidate with the oldest `added_at`.
3. If several share that exact `added_at`, pick the one with the HIGHEST id, that is, the one lowest in `shelf list`.

## 3. What it should answer (written before building)
#12 to-read  2026-11-28T08:47:55+00:00  Babel / R. F. Kuang
#9  to-read  2026-05-11T19:40:26+00:00  The Fifth Season / N. K. Jemisin
#6  to-read  2026-05-11T19:40:26+00:00  I, Robot / Isaac Asimov

## 4. What came out
Tests before implementation:
Ran 17 tests in 2.329s
FAILED (failures=31)

Tests after implementation:
Ran 41 tests in 4.933s
OK

Real output:
cp issues/next-book/reader-shelf.json /tmp/next-book.json
SHELF_PATH=/tmp/next-book.json python3 -m shelf next
#9 [to-read] The Fifth Season by N. K. Jemisin

SHELF_PATH=/tmp/next-book.json python3 -m shelf finish 9
SHELF_PATH=/tmp/next-book.json python3 -m shelf next
#6 [to-read] I, Robot by Isaac Asimov

SHELF_PATH=/tmp/next-book.json python3 -m shelf finish 6
SHELF_PATH=/tmp/next-book.json python3 -m shelf next
#8 [to-read] Piranesi by Susanna Clarke
The output is different because of my own mistake: I didn't take into account the "added_at" field