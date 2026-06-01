from pathlib import Path

from exam_cardforge.exporters import write_anki_csv
from exam_cardforge.models import Card


def test_write_anki_csv(tmp_path: Path):
    output = tmp_path / "cards.csv"
    count = write_anki_csv(
        [Card(front="Q", back="A", tags=("408", "os"), deck="408::OS")],
        output,
    )

    content = output.read_text(encoding="utf-8-sig")
    assert count == 1
    assert "Front,Back,Tags,Deck,Note Type" in content
    assert "408 os" in content
    assert "408::OS" in content
