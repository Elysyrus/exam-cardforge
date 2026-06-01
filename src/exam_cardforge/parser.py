from __future__ import annotations

import shlex
from pathlib import Path

from .models import Card, ParseError


def parse_document(text: str, source: str = "<string>") -> list[Card]:
    """Parse all :::card blocks in a Markdown document."""
    lines = text.splitlines()
    cards: list[Card] = []
    index = 0

    while index < len(lines):
        stripped = lines[index].strip()
        if not stripped.startswith(":::card") and not stripped.startswith(":::cloze"):
            index += 1
            continue

        start_line = index + 1
        block_type = "cloze" if stripped.startswith(":::cloze") else "card"
        raw_attrs = stripped.removeprefix(f":::{block_type}").strip()
        attrs = _parse_attrs(raw_attrs, source, start_line)
        body: list[str] = []
        index += 1

        while index < len(lines) and lines[index].strip() != ":::":
            body.append(lines[index])
            index += 1

        if index >= len(lines):
            raise ParseError(f"{source}:{start_line}: card block is not closed with :::")

        if block_type == "cloze":
            card = _parse_cloze_body(body, attrs, source, start_line)
        else:
            card = _parse_card_body(body, attrs, source, start_line)
        card.validate()
        cards.append(card)
        index += 1

    return cards


def parse_paths(paths: list[Path]) -> list[Card]:
    markdown_files = _collect_markdown_files(paths)
    cards: list[Card] = []
    for path in markdown_files:
        cards.extend(parse_document(path.read_text(encoding="utf-8"), str(path)))
    return cards


def _collect_markdown_files(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        if path.is_dir():
            files.extend(sorted(path.rglob("*.md")))
        elif path.suffix.lower() in {".md", ".markdown"}:
            files.append(path)
        else:
            raise ParseError(f"{path}: expected a Markdown file or directory")
    return files


def _parse_attrs(raw: str, source: str, line: int) -> dict[str, str]:
    attrs: dict[str, str] = {}
    if not raw:
        return attrs

    try:
        parts = shlex.split(raw)
    except ValueError as exc:
        raise ParseError(f"{source}:{line}: invalid card attributes: {exc}") from exc

    for part in parts:
        if "=" not in part:
            raise ParseError(f"{source}:{line}: invalid attribute {part!r}; use key=value")
        key, value = part.split("=", 1)
        attrs[key.strip()] = value.strip()
    return attrs


def _parse_card_body(
    body: list[str],
    attrs: dict[str, str],
    source: str,
    line: int,
) -> Card:
    front_lines: list[str] = []
    back_lines: list[str] = []
    current: list[str] | None = None

    for raw_line in body:
        stripped = raw_line.strip()
        if stripped == "Q:" or stripped.startswith("Q: "):
            current = front_lines
            content = raw_line.split("Q:", 1)[1].strip()
            if content:
                current.append(content)
            continue
        if stripped == "A:" or stripped.startswith("A: "):
            current = back_lines
            content = raw_line.split("A:", 1)[1].strip()
            if content:
                current.append(content)
            continue
        if current is not None:
            current.append(raw_line)

    tags = tuple(
        tag.strip()
        for tag in attrs.get("tags", "").replace(";", ",").split(",")
        if tag.strip()
    )

    return Card(
        front="\n".join(front_lines).strip(),
        back="\n".join(back_lines).strip(),
        tags=tags,
        deck=attrs.get("deck", "").strip(),
        source=source,
        line=line,
    )


def _parse_cloze_body(
    body: list[str],
    attrs: dict[str, str],
    source: str,
    line: int,
) -> Card:
    text = "\n".join(body).strip()
    tags = tuple(
        tag.strip()
        for tag in attrs.get("tags", "").replace(";", ",").split(",")
        if tag.strip()
    )

    return Card(
        front=text,
        back="",
        tags=tags,
        deck=attrs.get("deck", "").strip(),
        note_type="Cloze",
        source=source,
        line=line,
    )
