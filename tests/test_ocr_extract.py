from pathlib import Path

from docintel.ocr_extract import heuristic_extract

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample_data"


def test_heuristic_extract_finds_revision_and_date():
    pages = heuristic_extract(SAMPLE_DIR / "aspen_610_operator_manual.pdf")
    assert pages[0].field_values.get("revision_number") == "B"
    assert pages[0].field_values.get("revision_date") == "8/2/2024"


def test_heuristic_extract_finds_part_numbers():
    pages = heuristic_extract(SAMPLE_DIR / "aspen_610_operator_manual.pdf")
    assert "552019" in pages[1].field_values.get("part_numbers", [])


def test_heuristic_extract_low_confidence_when_no_matches():
    pages = heuristic_extract(SAMPLE_DIR / "aspen_610_operator_manual.pdf")
    blank_pages = [p for p in pages if not p.field_values]
    assert all(p.confidence == 0.0 for p in blank_pages)
