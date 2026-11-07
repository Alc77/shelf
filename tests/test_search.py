from tests.support import ShelfTestCase


class SearchCommandTest(ShelfTestCase):
    def test_search_matches_by_title(self):
        self.shelf("add", "Dune", "Frank Herbert")
        self.shelf("add", "Kindred", "Octavia E. Butler")

        result = self.shelf("search", "Dune")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "#1 [to-read] Dune by Frank Herbert\n")

    def test_search_matches_by_author(self):
        self.shelf("add", "Dune", "Frank Herbert")
        self.shelf("add", "Kindred", "Octavia E. Butler")

        result = self.shelf("search", "Butler")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "#2 [to-read] Kindred by Octavia E. Butler\n")

    def test_search_ignores_case_and_accents(self):
        self.shelf(
            "add",
            "One Hundred Years of Solitude",
            "Gabriel García Márquez",
        )

        result = self.shelf("search", "GARCÍA")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout,
            "#1 [to-read] One Hundred Years of Solitude by Gabriel García Márquez\n",
        )

    def test_search_with_no_match_prints_a_message(self):
        self.shelf("add", "Dune", "Frank Herbert")

        result = self.shelf("search", "nonexistent")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, 'No books match "nonexistent".\n')

    def test_search_does_not_modify_the_shelf_file(self):
        self.shelf("add", "Dune", "Frank Herbert")
        before = self.shelf_path.read_text(encoding="utf-8")

        self.shelf("search", "Dune")

        self.assertEqual(self.shelf_path.read_text(encoding="utf-8"), before)

    def test_search_without_text_is_a_usage_error(self):
        result = self.shelf("search")

        self.assertEqual(result.returncode, 2)
        self.assertIn("usage: shelf", result.stderr)
