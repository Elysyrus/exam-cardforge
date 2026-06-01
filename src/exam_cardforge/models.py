from __future__ import annotations

from dataclasses import dataclass, field


class ParseError(ValueError):
    """Raised when a note block cannot be converted into a card."""


@dataclass(frozen=True)
class Card:
    front: str
    back: str
    tags: tuple[str, ...] = field(default_factory=tuple)
    deck: str = ""
    note_type: str = "Basic"
    source: str = "<string>"
    line: int = 1

    def validate(self) -> None:
        if not self.front.strip():
            raise ParseError(f"{self.source}:{self.line}: card is missing Q: content")
        if self.note_type != "Cloze" and not self.back.strip():
            raise ParseError(f"{self.source}:{self.line}: card is missing A: content")
        if self.note_type == "Cloze" and "{{c" not in self.front:
            raise ParseError(f"{self.source}:{self.line}: cloze card is missing {{c1::...}} text")
