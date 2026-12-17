import json

from tests.support import ShelfTestCase

BATCH = "2026-05-11T19:40:26+00:00"
NOTHING_WAITING = "Nothing is waiting to be read. Add a book with: shelf add TITLE AUTHOR\n"


def book(book_id, title, author="Some Author", status="to-read", added_at=BATCH):
    """One record of the shelf file. ``shelf add`` cannot set ``added_at``."""
    return {
        "id": book_id,
        "title": title,
        "author": author,
        "status": status,
        "added_at": added_at,
        "finished_at": added_at if status == "done" else None,
    }


# The shelf attached to the issue "What do I read next?".
READER_SHELF = [
    book(1, "Dune", "Frank Herbert", "done", "2026-05-04T18:12:40+00:00"),
    book(2, "Kindred", "Octavia E. Butler", "reading", "2026-05-04T18:13:05+00:00"),
    book(3, "A Wizard of Earthsea", "Ursula K. Le Guin", "done"),
    book(4, "Piranesi", "Susanna Clarke", "done"),
    book(5, "A Wizard of Earthsea", "Ursula K. Le Guin"),
    book(6, "I, Robot", "Isaac Asimov"),
    book(7, "A Psalm for the Wild-Built", "Becky Chambers"),
    book(8, "Piranesi", "Susanna Clarke"),
    book(9, "The Fifth Season", "N. K. Jemisin"),
    book(10, "Project Hail Mary", "Andy Weir", added_at="2026-08-23T10:05:48+00:00"),
    book(11, "Station Eleven", "Emily St. John Mandel", "done", "2026-10-17T20:31:09+00:00"),
    book(12, "Babel", "R. F. Kuang", added_at="2026-11-28T08:47:55+00:00"),
]


class NextCommandTest(ShelfTestCase):
    def write_shelf(self, *books):
        self.shelf_path.write_text(json.dumps(list(books), indent=2) + "\n", encoding="utf-8")

    def assert_next_is(self, expected_line):
        result = self.shelf("next")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, expected_line + "\n")

    def test_the_oldest_to_read_book_wins(self):
        self.write_shelf(
            book(1, "Emma", added_at="2026-03-01T09:00:00+00:00"),
            book(2, "Persuasion", added_at="2026-01-01T09:00:00+00:00"),
        )

        self.assert_next_is("#2 [to-read] Persuasion by Some Author")

    def test_an_older_book_beats_a_newer_one_whose_title_sorts_earlier(self):
        self.write_shelf(
            book(1, "Zorba the Greek", added_at="2026-01-01T09:00:00+00:00"),
            book(2, "Anna Karenina", added_at="2026-02-01T09:00:00+00:00"),
        )

        self.assert_next_is("#1 [to-read] Zorba the Greek by Some Author")

    def test_added_at_is_compared_as_a_moment_and_not_as_text(self):
        # 10:00 at +02:00 is 08:00 UTC: earlier than 09:00 UTC, later as text.
        self.write_shelf(
            book(1, "Emma", added_at="2026-05-11T09:00:00+00:00"),
            book(2, "Persuasion", added_at="2026-05-11T10:00:00+02:00"),
        )

        self.assert_next_is("#2 [to-read] Persuasion by Some Author")

    def test_added_at_without_an_offset_is_read_as_utc(self):
        # A hand-edited shelf can hold a timestamp with no "+00:00".
        with self.subTest("it is older than a later UTC time"):
            self.write_shelf(
                book(1, "Emma", added_at="2026-05-11T19:40:26+00:00"),
                book(2, "Persuasion", added_at="2026-05-11T09:00:00"),
            )

            self.assert_next_is("#2 [to-read] Persuasion by Some Author")

        with self.subTest("it ties with the same UTC time"):
            self.write_shelf(
                book(1, "Persuasion", added_at="2026-05-11T19:40:26"),
                book(2, "Emma", added_at="2026-05-11T19:40:26+00:00"),
            )

            self.assert_next_is("#2 [to-read] Emma by Some Author")

    def test_a_tie_goes_to_the_alphabetically_first_title(self):
        self.write_shelf(book(1, "Persuasion"), book(2, "Emma"))

        self.assert_next_is("#2 [to-read] Emma by Some Author")

    def test_a_leading_a_or_an_is_ignored_when_comparing(self):
        for title in ("A Room with a View", "An Ideal Husband", "a room with a view", "AN IDEAL HUSBAND"):
            with self.subTest(title=title):
                self.write_shelf(book(1, title), book(2, "Emma"))

                self.assert_next_is("#2 [to-read] Emma by Some Author")

    def test_a_leading_the_is_ignored_when_comparing(self):
        for title in ("The Aleph", "the aleph", "THE ALEPH"):
            with self.subTest(title=title):
                self.write_shelf(book(1, "Middlemarch"), book(2, title))

                self.assert_next_is(f"#2 [to-read] {title} by Some Author")

    def test_a_word_that_only_starts_like_an_article_is_kept(self):
        cases = [
            # "Another" is not "An" + "other": it sorts under A, before B.
            ("Another Country", "Brave New World", "Another Country"),
            # "Theatre" is not "The" + "atre": it sorts under T, after M.
            ("Theatre", "Middlemarch", "Middlemarch"),
            # A title that is only an article is compared as it is.
            ("The", "Middlemarch", "Middlemarch"),
        ]
        for first, second, expected in cases:
            with self.subTest(first=first, second=second):
                self.write_shelf(book(1, first), book(2, second))

                result = self.shelf("next")

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"[to-read] {expected} by Some Author", result.stdout)

    def test_the_comparison_ignores_case(self):
        self.write_shelf(book(1, "Persuasion"), book(2, "emma"))

        self.assert_next_is("#2 [to-read] emma by Some Author")

    def test_a_tie_on_date_and_title_goes_to_the_lowest_id(self):
        self.write_shelf(book(7, "Piranesi"), book(4, "The Piranesi"), book(9, "piranesi"))

        self.assert_next_is("#4 [to-read] The Piranesi by Some Author")

    def test_a_to_read_copy_of_a_done_book_is_suggested_like_any_other(self):
        self.write_shelf(
            book(1, "Dune", "Frank Herbert", "done"),
            book(2, "Dune", "Frank Herbert"),
            book(3, "Kindred", "Octavia E. Butler"),
        )

        self.assert_next_is("#2 [to-read] Dune by Frank Herbert")

    def test_reading_and_done_books_are_never_suggested(self):
        self.write_shelf(
            book(1, "Aardvark", status="reading", added_at="2026-01-01T09:00:00+00:00"),
            book(2, "Abacus", status="done", added_at="2026-01-01T09:00:00+00:00"),
            book(3, "Zebra", added_at="2026-06-01T09:00:00+00:00"),
        )

        self.assert_next_is("#3 [to-read] Zebra by Some Author")

    def test_no_to_read_books_prints_a_message(self):
        self.write_shelf(book(1, "Dune", status="done"), book(2, "Kindred", status="reading"))

        result = self.shelf("next")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, NOTHING_WAITING)

    def test_an_empty_shelf_prints_the_same_message(self):
        result = self.shelf("next")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, NOTHING_WAITING)

    def test_next_does_not_modify_the_shelf_file(self):
        self.write_shelf(*READER_SHELF)
        before = self.shelf_path.read_text(encoding="utf-8")

        result = self.shelf("next")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.shelf_path.read_text(encoding="utf-8"), before)

    def test_an_extra_argument_is_a_usage_error(self):
        result = self.shelf("next", "soon")

        self.assertEqual(result.returncode, 2)
        self.assertIn("unrecognized arguments: soon", result.stderr)

    def test_help_states_the_rule(self):
        result = self.shelf("next", "--help")

        self.assertEqual(result.returncode, 0, result.stderr)
        text = " ".join(result.stdout.split())
        self.assertIn("waiting the longest", text)
        self.assertIn("alphabetically by title", text)
        self.assertIn("lowest id", text)

    def test_the_readers_shelf_from_the_issue(self):
        self.write_shelf(*READER_SHELF)
        expected = [
            (9, "#9 [to-read] The Fifth Season by N. K. Jemisin"),
            (6, "#6 [to-read] I, Robot by Isaac Asimov"),
            (8, "#8 [to-read] Piranesi by Susanna Clarke"),
            (7, "#7 [to-read] A Psalm for the Wild-Built by Becky Chambers"),
            (5, "#5 [to-read] A Wizard of Earthsea by Ursula K. Le Guin"),
            (10, "#10 [to-read] Project Hail Mary by Andy Weir"),
            (12, "#12 [to-read] Babel by R. F. Kuang"),
        ]

        for book_id, line in expected:
            with self.subTest(book=line):
                self.assert_next_is(line)
            self.shelf("finish", str(book_id))

        result = self.shelf("next")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, NOTHING_WAITING)
