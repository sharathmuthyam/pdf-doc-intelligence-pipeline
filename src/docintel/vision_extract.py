"""Vision-LLM field extraction for pages the heuristic pass couldn't handle.

Renders a page to an image and asks Claude to read structured fields off it
directly -- catches things regex can't, like a model name printed inside a
logo graphic, or a doc type that has to be inferred from layout/context.

Requires ANTHROPIC_API_KEY. Set DOCINTEL_MOCK_VISION=1 to run the pipeline
without an API key, using a deterministic stub extractor instead -- useful
for demos, tests, and CI.
"""

import base64
import json
import os

from .schema import PageExtraction

MODEL = "claude-sonnet-5"

EXTRACTION_PROMPT = """Look at this page from a technical manual and extract any of the
following fields you can confidently read. Respond with ONLY a JSON object,
no other text. Omit fields you cannot confidently determine.

Fields:
- doc_type: one of operator_manual, parts_manual, service_manual, instruction_bulletin, technical_service_bulletin
- model_name: the product/model name this manual covers
- manual_id: the document's own identifier/catalog number, if printed
- language: the primary language of this page (ISO 639-1 code)

Example response: {"doc_type": "operator_manual", "model_name": "Aspen 610", "language": "en"}"""


def _mock_extract(page_number: int) -> PageExtraction:
    """Stand-in used when no API key is configured.

    Returns no fields rather than fabricated ones: without a real model call
    there's nothing to honestly report for the vision-only fields (doc_type,
    model_name, manual_id, language). The heuristic pass still covers
    revision numbers, dates, and part numbers regardless of this.
    """
    return PageExtraction(page_number=page_number, field_values={}, confidence=0.0)


def extract_fields_from_image(image_bytes: bytes, page_number: int) -> PageExtraction:
    if os.environ.get("DOCINTEL_MOCK_VISION") == "1" or not os.environ.get("ANTHROPIC_API_KEY"):
        return _mock_extract(page_number)

    import anthropic

    client = anthropic.Anthropic()
    response = client.messages.create(
        model=MODEL,
        max_tokens=512,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": base64.b64encode(image_bytes).decode("ascii"),
                        },
                    },
                    {"type": "text", "text": EXTRACTION_PROMPT},
                ],
            }
        ],
    )

    text = "".join(block.text for block in response.content if block.type == "text")
    fields = _parse_json_response(text)
    if fields is None:
        return PageExtraction(page_number=page_number, field_values={}, confidence=0.0)

    return PageExtraction(page_number=page_number, field_values=fields, confidence=0.85)


def _parse_json_response(text: str) -> dict | None:
    """Parse a model reply as JSON, tolerating a wrapping markdown code fence.

    Vision models routinely wrap "JSON-only" responses in ```json ... ```
    despite instructions not to. Stripping an optional fence here avoids
    silently discarding a perfectly good extraction.
    """
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = stripped.split("\n", 1)[1] if "\n" in stripped else ""
        if stripped.endswith("```"):
            stripped = stripped[: -len("```")]
        stripped = stripped.strip()

    try:
        parsed = json.loads(stripped)
    except json.JSONDecodeError:
        return None

    return parsed if isinstance(parsed, dict) else None
