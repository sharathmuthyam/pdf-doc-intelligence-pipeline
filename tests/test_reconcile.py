from docintel.reconcile import reconcile
from docintel.schema import PageExtraction


def test_fill_once_keeps_highest_confidence_value():
    pages = [
        PageExtraction(page_number=0, field_values={"doc_type": "operator_manual"}, confidence=0.9),
        PageExtraction(page_number=1, field_values={"doc_type": "parts_manual"}, confidence=0.3),
    ]
    result = reconcile("test.pdf", pages)
    assert result.doc_type == "operator_manual"


def test_replace_keeps_later_page_value():
    pages = [
        PageExtraction(page_number=0, field_values={"revision_number": "B"}, confidence=0.6),
        PageExtraction(page_number=2, field_values={"revision_number": "C"}, confidence=0.6),
    ]
    result = reconcile("test.pdf", pages)
    assert result.revision_number == "C"


def test_append_accumulates_unique_values_across_pages():
    pages = [
        PageExtraction(page_number=0, field_values={"part_numbers": ["552019"]}, confidence=0.6),
        PageExtraction(page_number=1, field_values={"part_numbers": ["552020-1", "552019"]}, confidence=0.6),
    ]
    result = reconcile("test.pdf", pages)
    assert result.part_numbers == ["552019", "552020-1"]


def test_confidence_is_max_across_pages():
    pages = [
        PageExtraction(page_number=0, field_values={}, confidence=0.2),
        PageExtraction(page_number=1, field_values={}, confidence=0.85),
    ]
    result = reconcile("test.pdf", pages)
    assert result.confidence == 0.85


def test_no_pages_returns_defaults():
    result = reconcile("empty.pdf", [])
    assert result.doc_type == "unknown"
    assert result.confidence == 0.0
