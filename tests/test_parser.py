from pathlib import Path

import pytest

from exam_cardforge.models import ParseError
from exam_cardforge.parser import parse_document, parse_paths


def test_parse_single_card_with_tags():
    cards = parse_document(
        """# Note

:::card tags=408,os
Q: What is a process?
A: A running program with resources.
:::
"""
    )

    assert len(cards) == 1
    assert cards[0].front == "What is a process?"
    assert cards[0].back == "A running program with resources."
    assert cards[0].tags == ("408", "os")
    assert cards[0].note_type == "Basic"


def test_parse_multiline_card():
    cards = parse_document(
        """:::card tags=cpp
Q:
Explain vector growth.
A:
vector keeps contiguous storage.
When capacity is not enough, it reallocates.
:::
"""
    )

    assert cards[0].front == "Explain vector growth."
    assert "reallocates" in cards[0].back


def test_unclosed_block_raises_parse_error():
    with pytest.raises(ParseError, match="not closed"):
        parse_document(
            """:::card
Q: missing end
A: missing end
"""
        )


def test_parse_paths_accepts_directory(tmp_path: Path):
    note = tmp_path / "note.md"
    note.write_text(
        """:::card tags=math
Q: derivative of x^2?
A: 2x
:::
""",
        encoding="utf-8",
    )

    cards = parse_paths([tmp_path])
    assert len(cards) == 1
    assert cards[0].tags == ("math",)


def test_parse_card_with_deck():
    cards = parse_document(
        """:::card tags=408 deck=408::OS
Q: What is a process?
A: A running program.
:::
"""
    )

    assert cards[0].deck == "408::OS"


def test_parse_cloze_card():
    cards = parse_document(
        """:::cloze tags=english deck=English::Reading
The word {{c1::derive}} means to get something from a source.
:::
"""
    )

    assert cards[0].front.startswith("The word {{c1::derive}}")
    assert cards[0].back == ""
    assert cards[0].tags == ("english",)
    assert cards[0].deck == "English::Reading"
    assert cards[0].note_type == "Cloze"


def test_cloze_card_requires_cloze_marker():
    with pytest.raises(ParseError, match="missing"):
        parse_document(
            """:::cloze tags=english
This is only normal text.
:::
"""
        )
