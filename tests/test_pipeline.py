import csv
import os
from pathlib import Path

from docintel.pipeline import run

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample_data"


def test_pipeline_runs_end_to_end(tmp_path):
    os.environ["DOCINTEL_MOCK_VISION"] = "1"
    out_path = tmp_path / "results.csv"

    results = run(SAMPLE_DIR, out_path)

    assert len(results) == 2
    assert out_path.exists()

    with open(out_path) as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 2
    assert rows[0]["source_file"] == "aspen_610_operator_manual.pdf"
    assert rows[0]["revision_number"] in ("B", "C")
