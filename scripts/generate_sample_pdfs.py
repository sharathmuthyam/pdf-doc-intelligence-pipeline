"""Generate a couple of synthetic technical-manual-style PDFs for the demo.

No real manuals are needed to try this pipeline -- this creates small
public-domain sample PDFs with the same structural cues (revision stamps,
part number tables) the real extraction logic looks for.
"""

from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample_data"


def make_operator_manual(path: Path) -> None:
    c = canvas.Canvas(str(path), pagesize=letter)

    c.setFont("Helvetica-Bold", 20)
    c.drawString(72, 700, "Aspen 610 Operator Manual")
    c.setFont("Helvetica", 12)
    c.drawString(72, 670, "Rev. B")
    c.drawString(72, 650, "8/2/2024")
    c.showPage()

    c.setFont("Helvetica", 12)
    c.drawString(72, 700, "Replacement Parts")
    c.drawString(72, 670, "Filter assembly: 552019")
    c.drawString(72, 650, "Drive belt: 552020-1")
    c.showPage()

    c.setFont("Helvetica", 12)
    c.drawString(72, 700, "Appendix: Revision History")
    c.drawString(72, 670, "Rev. C")
    c.drawString(72, 650, "1/15/2025 - corrected torque spec")
    c.showPage()

    c.save()


def make_parts_bulletin(path: Path) -> None:
    c = canvas.Canvas(str(path), pagesize=letter)
    c.setFont("Helvetica-Bold", 18)
    c.drawString(72, 700, "Technical Service Bulletin TSB-4471")
    c.setFont("Helvetica", 12)
    c.drawString(72, 670, "Rev. A")
    c.drawString(72, 650, "3/11/2025")
    c.drawString(72, 620, "Affected part: 601188")
    c.showPage()
    c.save()


def main() -> None:
    SAMPLE_DIR.mkdir(exist_ok=True)
    make_operator_manual(SAMPLE_DIR / "aspen_610_operator_manual.pdf")
    make_parts_bulletin(SAMPLE_DIR / "tsb_4471.pdf")
    print(f"Wrote sample PDFs to {SAMPLE_DIR}")


if __name__ == "__main__":
    main()
