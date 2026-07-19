"""CLI entrypoint: run the full extraction pipeline over a directory of PDFs.

Usage:
    python -m docintel.pipeline sample_data/ --out results.csv
"""

import argparse
import csv
from pathlib import Path

import fitz

from .ocr_extract import heuristic_extract, render_page_image
from .reconcile import reconcile
from .schema import DocumentMetadata
from .vision_extract import extract_fields_from_image

CSV_COLUMNS = [
    "source_file",
    "doc_type",
    "model_name",
    "manual_id",
    "revision_number",
    "revision_date",
    "language",
    "part_numbers",
    "confidence",
]

# Fields the heuristic pass can't reliably get from raw text; fall back to vision for these.
VISION_ONLY_FIELDS = {"doc_type", "model_name", "manual_id", "language"}


def process_pdf(pdf_path: Path) -> DocumentMetadata:
    pages = heuristic_extract(pdf_path)

    needs_vision = any(not VISION_ONLY_FIELDS.issubset(p.field_values.keys()) for p in pages)
    if needs_vision:
        with fitz.open(pdf_path) as doc:
            page_indices = [0, len(doc) - 1] if len(doc) > 1 else [0]
            for i in page_indices:
                image = render_page_image(doc, i)
                vision_page = extract_fields_from_image(image, i)
                if vision_page.field_values:
                    pages.append(vision_page)

    return reconcile(pdf_path.name, pages)


def run(input_dir: Path, out_path: Path) -> list[DocumentMetadata]:
    results = [process_pdf(pdf) for pdf in sorted(input_dir.glob("*.pdf"))]

    with open(out_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for r in results:
            row = r.model_dump()
            row["part_numbers"] = ";".join(row["part_numbers"])
            row["doc_type"] = row["doc_type"].value if hasattr(row["doc_type"], "value") else row["doc_type"]
            writer.writerow(row)

    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path, help="Directory of PDFs to process")
    parser.add_argument("--out", type=Path, default=Path("results.csv"))
    args = parser.parse_args()

    results = run(args.input_dir, args.out)
    print(f"Processed {len(results)} document(s) -> {args.out}")


if __name__ == "__main__":
    main()
