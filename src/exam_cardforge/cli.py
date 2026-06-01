from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from .exporters import write_anki_csv
from .models import ParseError
from .parser import parse_paths

SAMPLE_NOTE = """# 408 data structure review

:::card tags=408,data-structure,stack
Q: 栈为什么适合检查括号匹配？
A: 因为括号匹配具有“后打开的先关闭”的特点，正好对应栈的后进先出。
:::

:::card tags=408,os,process deck=408::OS
Q: 进程和程序的核心区别是什么？
A: 程序是静态代码，进程是程序在某次运行中的动态实体，拥有运行状态和资源。
:::

:::cloze tags=408,co,memory deck=408::ComputerOrganization
局部性原理包括{{c1::时间局部性}}和{{c2::空间局部性}}。
:::
"""


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "build":
            cards = parse_paths([Path(item) for item in args.inputs])
            count = write_anki_csv(cards, Path(args.output))
            print(f"Wrote {count} cards to {args.output}")
            return 0
        if args.command == "stats":
            cards = parse_paths([Path(item) for item in args.inputs])
            print_stats(cards)
            return 0
        if args.command == "lint":
            cards = parse_paths([Path(item) for item in args.inputs])
            return lint_cards(cards)
        if args.command == "sample":
            output = Path(args.output)
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(SAMPLE_NOTE, encoding="utf-8")
            print(f"Wrote sample note to {output}")
            return 0
    except ParseError as exc:
        parser.exit(2, f"error: {exc}\n")

    parser.print_help()
    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="exam-cardforge",
        description="Turn structured Markdown exam notes into Anki import CSV files.",
    )
    subparsers = parser.add_subparsers(dest="command")

    build = subparsers.add_parser("build", help="Build an Anki CSV from Markdown notes.")
    build.add_argument("inputs", nargs="+", help="Markdown files or directories.")
    build.add_argument("-o", "--output", default="dist/anki-cards.csv", help="Output CSV path.")

    stats = subparsers.add_parser("stats", help="Show card counts by tag.")
    stats.add_argument("inputs", nargs="+", help="Markdown files or directories.")

    lint = subparsers.add_parser("lint", help="Validate notes and detect duplicate questions.")
    lint.add_argument("inputs", nargs="+", help="Markdown files or directories.")

    sample = subparsers.add_parser("sample", help="Write a sample note file.")
    sample.add_argument("-o", "--output", default="examples/408.md", help="Sample Markdown path.")

    return parser


def print_stats(cards: list) -> None:
    print(f"cards: {len(cards)}")
    tag_counts = Counter(tag for card in cards for tag in card.tags)
    for tag, count in tag_counts.most_common():
        print(f"{tag}: {count}")


def lint_cards(cards: list) -> int:
    by_front = Counter(card.front.casefold() for card in cards)
    duplicates = {front for front, count in by_front.items() if count > 1}

    if not duplicates:
        print(f"OK: {len(cards)} cards checked")
        return 0

    print("Duplicate card fronts found:")
    for card in cards:
        if card.front.casefold() in duplicates:
            print(f"- {card.source}:{card.line}: {card.front}")
    return 1
