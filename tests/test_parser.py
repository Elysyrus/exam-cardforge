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

