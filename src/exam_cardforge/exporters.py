from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable

from .models import Card


def write_anki_csv(cards: Iterable[Card], output: Path) -> int:
    """Write cards in a simple CSV format for Anki import."""
    output.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with output.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["Front", "Back", "Tags", "Deck", "Note Type"])
        for card in cards:
            writer.writerow([card.front, card.back, " ".join(card.tags), card.deck, card.note_type])
            count += 1
    return count
