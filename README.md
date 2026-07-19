# docintel — PDF Document Intelligence Pipeline

Extracts structured metadata from technical-manual PDFs (operator manuals,
parts catalogs, service bulletins) and writes it out as a clean CSV, ready
for a BI tool or a database load.

Built to demonstrate the shape of a real document-intelligence pipeline: a
cheap heuristic pass first, a vision-LLM pass only where needed, and an
explicit merge policy for reconciling values read from multiple pages of the
same document.

## Why two extraction passes

Most technical manuals are digitally authored, so a lot of structure (revision
stamps, part numbers, dates) is sitting right there in the embedded PDF text
and can be pulled out with regex for near-zero cost. What text alone can't
reliably give you — a model name inside a logo graphic, a document type that
has to be inferred from layout — goes to a vision-LLM pass instead. Running
every page through an LLM is unnecessary and slow; running regex-only misses
real fields. This pipeline does the cheap pass first and only escalates
specific pages to the model.

## Reconciling multi-page extraction

A document's fields don't all behave the same way when values are read from
multiple pages:

| Cardinality | Behavior | Example field |
|---|---|---|
| `FILL_ONCE` | first *highest-confidence* read wins, later noise ignored | `doc_type` |
| `REPLACE` | later pages supersede earlier ones | `revision_number` (an errata page corrects the cover) |
| `APPEND` | values accumulate, de-duplicated | `part_numbers` |

See [`src/docintel/reconcile.py`](src/docintel/reconcile.py) for the merge
logic and [`src/docintel/schema.py`](src/docintel/schema.py) for the field →
cardinality mapping.

## Running it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# generates two small synthetic sample PDFs, no external data needed
python scripts/generate_sample_pdfs.py

python -m docintel.pipeline sample_data/ --out results.csv
```

By default, without an `ANTHROPIC_API_KEY` set, the vision-only fields
(`doc_type`, `model_name`, `manual_id`, `language`) are left blank rather than
faked — the heuristic-derived fields (`revision_number`, `revision_date`,
`part_numbers`) still populate normally. Set `ANTHROPIC_API_KEY` to enable the
real vision pass end-to-end.

## Tests

```bash
DOCINTEL_MOCK_VISION=1 python -m pytest -v
```

## Layout

```
src/docintel/
  schema.py          # pydantic models + field merge-cardinality map
  ocr_extract.py      # embedded-text extraction + regex field matching
  vision_extract.py   # Claude vision extraction (+ mock fallback for demos/CI)
  reconcile.py         # multi-page merge policy
  pipeline.py          # CLI orchestrator -> CSV
scripts/generate_sample_pdfs.py   # synthetic sample data generator
tests/
```

## License

MIT
