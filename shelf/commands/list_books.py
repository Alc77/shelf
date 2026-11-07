"""shelf list [--status STATUS]"""

from __future__ import annotations

import argparse
import sys

from shelf.models import STATUSES
from shelf.store import Store


def register(subparsers) -> None:
    parser = subparsers.add_parser("list", help="show the books on your shelf")
    parser.add_argument("--status", help="show only books with this status: to-read, reading or done")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    if args.status is not None and args.status not in STATUSES:
        print(
            f"shelf: error: invalid status {args.status!r} (choose from {', '.join(STATUSES)})",
            file=sys.stderr,
        )
        return 2
    books = store.load()
    if args.status is not None:
        books = [book for book in books if book.status == args.status]
        if not books:
            print(f"No books with status {args.status}.")
            return 0
    elif not books:
        print("Your shelf is empty. Add a book with: shelf add TITLE AUTHOR")
        return 0
    for book in books:
        print(book)
    return 0
