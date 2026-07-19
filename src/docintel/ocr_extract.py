"""Lightweight text + heuristic field extraction from PDF pages.

This is the fast first pass: pull embedded text (most technical manuals are
digitally authored, not scanned), and pattern-match obvious fields like
revision numbers and part numbers before falling back to the more expensive
vision-LLM pass in vision_extract.py.
"""

import re
from pathlib import Path

import fitz  # PyMuPDF

from .schema import PageExtraction

REVISION_RE = re.compile(r"\bRev(?:ision)?\.?\s*([A-Z0-9]{1,3})\b", re.IGNORECASE)
DATE_RE = re.compile(r"\b(\d{1,2}/\d{1,2}/\d{2,4})\b")
PART_NUMBER_RE = re.compile(r"\b(\d{6,7}(?:-\d{1,3})?)\b")


def render_page_image(doc: "fitz.Document", page_number: int, zoom: float = 2.0) -> bytes:
    """Render a page to PNG bytes, for use by the vision extraction pass."""
    page = doc[page_number]
    matrix = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=matrix)
    return pix.tobytes("png")


def extract_page_text(pdf_path: Path) -> list[str]:
    with fitz.open(pdf_path) as doc:
        return [page.get_text() for page in doc]


def heuristic_extract(pdf_path: Path, page_indices: list[int] | None = None) -> list[PageExtraction]:
    """Pattern-match obvious fields directly from embedded PDF text.

    Cheap and works for well-formed manuals; anything it can't confidently
    extract is left for the vision pass.
    """
    pages_text = extract_page_text(pdf_path)
    indices = page_indices if page_indices is not None else range(len(pages_text))

    results = []
    for i in indices:
        text = pages_text[i]
        fields: dict[str, str | list[str]] = {}

        if match := REVISION_RE.search(text):
            fields["revision_number"] = match.group(1)
        if match := DATE_RE.search(text):
            fields["revision_date"] = match.group(1)
        if parts := sorted(set(PART_NUMBER_RE.findall(text))):
            fields["part_numbers"] = parts

        confidence = 0.6 if fields else 0.0
        results.append(PageExtraction(page_number=i, field_values=fields, confidence=confidence))

    return results
