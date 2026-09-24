from pathlib import Path
import textwrap

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent
source_path = ROOT / "papers_reading_summary.md"
pdf_path = ROOT / "papers_reading_summary.pdf"

PAGE_WIDTH, PAGE_HEIGHT = A4
LEFT = 58
RIGHT = 58
TOP = 58
BOTTOM = 52
TEXT_WIDTH = PAGE_WIDTH - LEFT - RIGHT
TITLE_COLOR = HexColor("#234E70")
BODY_COLOR = HexColor("#20252A")
MUTED_COLOR = HexColor("#66727D")
ACCENT_COLOR = HexColor("#D97A43")


def wrap_paragraph(text: str, font: str, size: float) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = word if not current else f"{current} {word}"
        if stringWidth(candidate, font, size) <= TEXT_WIDTH:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_footer(page_number: int) -> None:
    pdf.setStrokeColor(HexColor("#D9E1E7"))
    pdf.line(LEFT, 35, PAGE_WIDTH - RIGHT, 35)
    pdf.setFillColor(MUTED_COLOR)
    pdf.setFont("Helvetica", 8)
    pdf.drawString(LEFT, 22, "Tactile sensing reading summary")
    pdf.drawRightString(PAGE_WIDTH - RIGHT, 22, f"{page_number}")


def new_page() -> None:
    global page_number, y
    if page_number:
        draw_footer(page_number)
        pdf.showPage()
    page_number += 1
    y = PAGE_HEIGHT - TOP


def ensure_space(amount: float) -> None:
    global y
    if y - amount < BOTTOM:
        new_page()


lines = source_path.read_text(encoding="utf-8").splitlines()
pdf = canvas.Canvas(str(pdf_path), pagesize=A4)
pdf.setTitle("Reading Summary: Tactile Sensing for Contact-Rich Robot Manipulation")
page_number = 0
y = 0
new_page()

for raw_line in lines:
    line = raw_line.strip()
    if not line:
        y -= 8
        continue

    if line.startswith("# "):
        text = line[2:].strip()
        ensure_space(56)
        pdf.setFillColor(TITLE_COLOR)
        pdf.setFont("Helvetica-Bold", 19)
        for wrapped in wrap_paragraph(text, "Helvetica-Bold", 19):
            pdf.drawString(LEFT, y, wrapped)
            y -= 23
        pdf.setFillColor(ACCENT_COLOR)
        pdf.rect(LEFT, y + 3, 54, 3, fill=1, stroke=0)
        y -= 18
        continue

    if line.startswith("## "):
        text = line[3:].strip()
        ensure_space(34)
        y -= 5
        pdf.setFillColor(TITLE_COLOR)
        pdf.setFont("Helvetica-Bold", 13)
        for wrapped in wrap_paragraph(text, "Helvetica-Bold", 13):
            pdf.drawString(LEFT, y, wrapped)
            y -= 17
        y -= 5
        continue

    if line.startswith("- "):
        text = line[2:].strip()
        ensure_space(30)
        pdf.setFillColor(BODY_COLOR)
        pdf.setFont("Helvetica", 9.4)
        wrapped = wrap_paragraph(text, "Helvetica", 9.4)
        for index, part in enumerate(wrapped):
            prefix = "• " if index == 0 else "  "
            pdf.drawString(LEFT + 8, y, prefix + part)
            y -= 13
        y -= 2
        continue

    if line.startswith("> "):
        text = line[2:].strip()
        ensure_space(32)
        pdf.setFillColor(MUTED_COLOR)
        pdf.setFont("Helvetica-Oblique", 10)
        for part in wrap_paragraph(text, "Helvetica-Oblique", 10):
            pdf.drawString(LEFT + 12, y, part)
            y -= 14
        y -= 4
        continue

    if line.startswith("**") and line.endswith("**"):
        line = line[2:-2]

    ensure_space(42)
    pdf.setFillColor(BODY_COLOR)
    pdf.setFont("Helvetica", 9.5)
    for part in wrap_paragraph(line, "Helvetica", 9.5):
        pdf.drawString(LEFT, y, part)
        y -= 13
    y -= 4

draw_footer(page_number)
pdf.save()
print(f"PDF generated: {pdf_path}")
