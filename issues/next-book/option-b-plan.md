# Plan: `shelf next`, ties broken alphabetically

Issue: [What do I read next?](https://github.com/Alc77/shelf/issues/5)

## Rule

`shelf next` prints the one book to read next.

1. Candidates are the books with status `to-read`. Books that are `reading` or
   `done` are ignored.
2. The candidate with the oldest `added_at` wins.
3. If several share that exact `added_at`, the one whose title comes first
   alphabetically wins. Before comparing, one leading article (`a`, `an` or
   `the`, in any case, followed by a space) is dropped from the title, and the
   rest is compared with `str.casefold()`.
4. If `added_at` and the compared title are both equal, the lowest id wins.

A to-read book with the same title and author as a `done` book is a planned
re-read. It counts like any other book.

Details of step 3:

- Only English articles are dropped: `a`, `an`, `the`.
- Only whole words count: "Another Country" and "Theatre" keep their first word.
- A title that is nothing but an article ("A", "The") is compared as it is.
- The article is dropped only for comparing. The book is printed with its full
  title.

## Behaviour

- No arguments. One line on stdout in the usual format, for example
  `#9 [to-read] The Fifth Season by N. K. Jemisin`.
- With no to-read books, or an empty or missing shelf, it prints
  `Nothing is waiting to be read. Add a book with: shelf add TITLE AUTHOR`
  and exits with 0.
- It never writes the shelf file.
- `shelf next --help` states the rule, tie-break included.
- `added_at` is compared as a parsed date and time, not as text.
- An `added_at` without a UTC offset is read as UTC.

## Files

- New: `shelf/commands/next.py` and `tests/test_next.py`.
- Unchanged: `models.py`, `store.py`, `cli.py`, the other commands and the
  README.

## Alternatives not taken

- **Ties go to the book lowest in the list (highest id).** The reader copies
  books in batches from a paper notebook, newest first, so inside a batch the
  last one entered really has waited the longest. Not taken because the rule
  only gives the right answer for someone who enters books in that order, and
  the help text cannot explain it without that backstory. The reader is happy
  with alphabetical order.
- **Skipping to-read books that match a finished one.** The reader keeps those
  on purpose, to re-read them.
- **Comparing the whole title, articles included.** Every "A …" and "The …"
  title would bunch together.

## Expected answers

On the reader's shelf (`reader-shelf.json`), where #5 to #9 were added in the
same second:

| Step | `shelf next` prints | Compared as |
| --- | --- | --- |
| Now | #9 The Fifth Season | fifth season |
| After finishing #9 | #6 I, Robot | i, robot |
| After finishing #6 | #8 Piranesi | piranesi |
| After finishing #8 | #7 A Psalm for the Wild-Built | psalm for the wild-built |
| After finishing #7 | #5 A Wizard of Earthsea | wizard of earthsea |
| After finishing #5 | #10 Project Hail Mary | added 2026-08-23 |
| After finishing #10 | #12 Babel | added 2026-11-28 |
| After finishing #12 | the "Nothing is waiting" message | |

- #8 and #5 are re-reads and must appear.
- #12 Babel comes last although its title sorts first: the alphabet only
  decides inside a tie.
- #2 Kindred (`reading`) is never suggested.

## Tests

Each test writes its shelf straight to the test's shelf file, because
`shelf add` stamps the current time.

- the oldest to-read book wins when the `added_at` values differ
- a tie on `added_at` goes to the alphabetically first title
- a leading "A", "An" or "The" is ignored when comparing
- "Another …" and "Theatre …" are not treated as articles
- the comparison ignores case
- a tie on `added_at` and on the compared title goes to the lowest id
- an older book beats a newer one whose title sorts earlier
- a to-read copy of a done book is suggested like any other
- `reading` and `done` books are never suggested
- no to-read books, and an empty shelf, print the message and exit with 0
- the shelf file is unchanged after `shelf next`
- an extra argument is a usage error (exit code 2)
- the full sequence in the table above

## Order to build

1. Write `tests/test_next.py` from the two sections above and see the tests
   fail.
2. Write `shelf/commands/next.py` until they pass.
3. Run the whole suite, then run `shelf next` against `reader-shelf.json` and
   compare with the expected answers.

## Open point

`shelf next` ignores the book in progress (#2 Kindred). The reader has not been
asked whether a book she is still reading should change the answer.
