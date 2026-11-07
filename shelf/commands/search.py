"""shelf search TEXT"""

from __future__ import annotations

import argparse

from shelf.store import Store


def register(subparsers) -> None:
    parser = subparsers.add_parser("search", help="search your shelf by title or author")
    parser.add_argument("text")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    text = args.text.casefold()
    matches = [
        book
        for book in store.load()
        if text in book.title.casefold() or text in book.author.casefold()
    ]
    if not matches:
        print(f'No books match "{args.text}".')
        return 0
    for book in matches:
        print(book)
    return 0
