"""Structured metadata schema for technical documents."""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class DocType(str, Enum):
    OPERATOR_MANUAL = "operator_manual"
    PARTS_MANUAL = "parts_manual"
    SERVICE_MANUAL = "service_manual"
    INSTRUCTION_BULLETIN = "instruction_bulletin"
    TECH_SERVICE_BULLETIN = "technical_service_bulletin"
    UNKNOWN = "unknown"


class MergeCardinality(str, Enum):
    """How a field behaves when merging values extracted from multiple pages."""

    REPLACE = "replace"        # last confident read wins (e.g. revision_date)
    FILL_ONCE = "fill_once"    # first confident read wins, later reads ignored (e.g. doc_type)
    APPEND = "append"          # values accumulate into a list (e.g. part_numbers)


FIELD_CARDINALITY: dict[str, MergeCardinality] = {
    "doc_type": MergeCardinality.FILL_ONCE,
    "model_name": MergeCardinality.FILL_ONCE,
    "manual_id": MergeCardinality.FILL_ONCE,
    "revision_number": MergeCardinality.REPLACE,
    "revision_date": MergeCardinality.REPLACE,
    "language": MergeCardinality.FILL_ONCE,
    "part_numbers": MergeCardinality.APPEND,
}


class DocumentMetadata(BaseModel):
    """Metadata extracted for a single source document."""

    source_file: str
    doc_type: DocType = DocType.UNKNOWN
    model_name: Optional[str] = None
    manual_id: Optional[str] = None
    revision_number: Optional[str] = None
    revision_date: Optional[str] = None
    language: Optional[str] = None
    part_numbers: list[str] = Field(default_factory=list)
    confidence: float = 0.0


class PageExtraction(BaseModel):
    """Raw extraction result for a single page, prior to reconciliation."""

    page_number: int
    field_values: dict[str, str | list[str]] = Field(default_factory=dict)
    confidence: float = 0.0
