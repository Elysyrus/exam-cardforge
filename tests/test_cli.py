from exam_cardforge.cli import lint_cards
from exam_cardforge.models import Card


def test_lint_cards_passes_without_duplicates(capsys):
    exit_code = lint_cards([Card(front="Q1", back="A1")])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "OK: 1 cards checked" in captured.out


def test_lint_cards_fails_on_duplicate_fronts(capsys):
    exit_code = lint_cards(
        [
            Card(front="Same question", back="A1", source="a.md", line=1),
            Card(front="same question", back="A2", source="b.md", line=5),
        ]
    )

    captured = capsys.readouterr()
    assert exit_code == 1
    assert "Duplicate card fronts found" in captured.out
    assert "a.md:1" in captured.out
    assert "b.md:5" in captured.out
