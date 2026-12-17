"""shelf next"""

from __future__ import annotations

import argparse
import re
from datetime import datetime, timezone

from shelf.models import Book
from shelf.store import Store

RULE = (
    "Show the book to read next: the to-read book that has been waiting the "
    "longest. Books added at the same moment are ordered alphabetically by "
    "title, ignoring a leading A, An or The. If the titles match too, the "
    "lowest id comes first."
)

# One leading article, only when a word follows it: "The Aleph", not "Theatre" or "The".
LEADING_ARTICLE = re.compile(r"^(a|an|the)\s+(?=\S)", re.IGNORECASE)


def register(subparsers) -> None:
    parser = subparsers.add_parser("next", help="show the book to read next", description=RULE)
    parser.set_defaults(handler=run)


def title_key(title: str) -> str:
    """The title as it is compared: without a leading article, ignoring case."""
    return LEADING_ARTICLE.sub("", title.strip()).casefold()


def added_moment(book: Book) -> datetime:
    """When the book was added. A timestamp without an offset is read as UTC."""
    moment = datetime.fromisoformat(book.added_at)
    return moment if moment.tzinfo is not None else moment.replace(tzinfo=timezone.utc)


def waiting_order(book: Book) -> tuple[datetime, str, int]:
    return (added_moment(book), title_key(book.title), book.id)


def run(args: argparse.Namespace, store: Store) -> int:
    waiting = [book for book in store.load() if book.status == "to-read"]
    if not waiting:
        print("Nothing is waiting to be read. Add a book with: shelf add TITLE AUTHOR")
        return 0
    print(min(waiting, key=waiting_order))
    return 0
