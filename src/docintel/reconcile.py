"""Merge per-page field extractions into one DocumentMetadata record.

Different fields need different merge behavior: a revision date should take
the most recent confident read (REPLACE), a doc type should lock in on first
confident read and ignore noisy later guesses (FILL_ONCE), and something like
part numbers should accumulate across every page they appear on (APPEND).
"""

from .schema import FIELD_CARDINALITY, DocumentMetadata, MergeCardinality, PageExtraction


def reconcile(source_file: str, pages: list[PageExtraction]) -> DocumentMetadata:
    by_confidence = sorted(pages, key=lambda p: p.confidence, reverse=True)
    by_page_order = sorted(pages, key=lambda p: p.page_number)

    merged: dict[str, object] = {}

    # FILL_ONCE: lock in the highest-confidence read, ignore weaker later guesses.
    for page in by_confidence:
        for field, value in page.field_values.items():
            if FIELD_CARDINALITY.get(field, MergeCardinality.REPLACE) is MergeCardinality.FILL_ONCE:
                merged.setdefault(field, value)

    # REPLACE: later pages supersede earlier ones (e.g. an errata page correcting a cover date).
    for page in by_page_order:
        for field, value in page.field_values.items():
            if FIELD_CARDINALITY.get(field, MergeCardinality.REPLACE) is MergeCardinality.REPLACE:
                merged[field] = value

    # APPEND: accumulate unique values seen across any page.
    for page in by_page_order:
        for field, value in page.field_values.items():
            if FIELD_CARDINALITY.get(field, MergeCardinality.REPLACE) is MergeCardinality.APPEND:
                bucket = merged.setdefault(field, [])
                values = value if isinstance(value, list) else [value]
                for v in values:
                    if v not in bucket:
                        bucket.append(v)

    confidence = max((p.confidence for p in pages), default=0.0)
    return DocumentMetadata(source_file=source_file, confidence=confidence, **merged)
