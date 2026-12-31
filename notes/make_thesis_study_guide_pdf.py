from __future__ import annotations

import argparse
import html
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    ListFlowable,
    ListItem,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "thesis_study_guide.md"
OUTPUT = ROOT / "thesis_study_guide.pdf"

INK = colors.HexColor("#23313A")
TEAL = colors.HexColor("#176B70")
RUST = colors.HexColor("#BB633D")
PALE = colors.HexColor("#EEF4F2")
GRID = colors.HexColor("#D4DEDA")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="GuideTitle", parent=styles["Title"], fontName="Helvetica-Bold",
    fontSize=25, leading=30, textColor=INK, alignment=TA_LEFT,
    spaceAfter=8 * mm,
))
styles.add(ParagraphStyle(
    name="GuideH2", parent=styles["Heading2"], fontName="Helvetica-Bold",
    fontSize=16, leading=20, textColor=TEAL, spaceBefore=7 * mm,
    spaceAfter=3 * mm, keepWithNext=True,
))
styles.add(ParagraphStyle(
    name="GuideH3", parent=styles["Heading3"], fontName="Helvetica-Bold",
    fontSize=11.5, leading=14, textColor=INK, spaceBefore=4 * mm,
    spaceAfter=2 * mm, keepWithNext=True,
))
styles.add(ParagraphStyle(
    name="GuideBody", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=9.3, leading=13.3, textColor=INK, spaceAfter=2.5 * mm,
    alignment=TA_LEFT, allowWidows=0, allowOrphans=0,
))
styles.add(ParagraphStyle(
    name="GuideBullet", parent=styles["GuideBody"], leftIndent=12,
    firstLineIndent=0, spaceAfter=1.2 * mm,
))
styles.add(ParagraphStyle(
    name="GuideQuote", parent=styles["GuideBody"], fontName="Helvetica-Oblique",
    textColor=TEAL, leftIndent=7, rightIndent=7, spaceAfter=0,
))
styles.add(ParagraphStyle(
    name="GuideTable", parent=styles["GuideBody"], fontSize=7.8,
    leading=10.2, spaceAfter=0,
))
styles.add(ParagraphStyle(
    name="GuideCode", parent=styles["Code"], fontName="Courier",
    fontSize=7.6, leading=10, leftIndent=5, rightIndent=5,
    backColor=PALE, borderColor=GRID, borderWidth=0.4, borderPadding=6,
))
styles.add(ParagraphStyle(
    name="GuideMeta", parent=styles["GuideBody"], fontSize=8.5,
    leading=11, textColor=colors.HexColor("#59666B"), spaceAfter=1.5 * mm,
))


def inline_markup(text: str) -> str:
    escaped = html.escape(text, quote=False)
    escaped = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        r'<link href="\2" color="#176B70">\1</link>',
        escaped,
    )
    escaped = re.sub(r"`([^`]+)`", r'<font name="Courier">\1</font>', escaped)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escaped)
    escaped = re.sub(r"\*(.+?)\*", r"<i>\1</i>", escaped)
    return escaped


def table_cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def build_table(lines: list[str], available_width: float) -> Table:
    raw_rows = [table_cells(line) for line in lines]
    if len(raw_rows) > 1 and all(re.fullmatch(r":?-{3,}:?", cell) for cell in raw_rows[1]):
        raw_rows.pop(1)
    column_count = max(len(row) for row in raw_rows)
    normalized = [row + [""] * (column_count - len(row)) for row in raw_rows]
    data = []
    for row_index, row in enumerate(normalized):
        cell_style = ParagraphStyle(
            name=f"TableCell{row_index}", parent=styles["GuideTable"],
            fontName="Helvetica-Bold" if row_index == 0 else "Helvetica",
            textColor=colors.white if row_index == 0 else INK,
        )
        data.append([Paragraph(inline_markup(cell), cell_style) for cell in row])
    table = Table(data, colWidths=[available_width / column_count] * column_count, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TEAL),
        ("BACKGROUND", (0, 1), (-1, -1), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.45, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return table


def parse_markdown(lines: list[str], available_width: float) -> list[object]:
    story: list[object] = []
    index = 0
    while index < len(lines):
        line = lines[index].rstrip()
        if not line.strip():
            index += 1
            continue

        if line.startswith("```"):
            index += 1
            code_lines = []
            while index < len(lines) and not lines[index].startswith("```"):
                code_lines.append(lines[index].rstrip())
                index += 1
            index += index < len(lines)
            story.append(Preformatted("\n".join(code_lines), styles["GuideCode"], maxLineLength=100))
            story.append(Spacer(1, 2 * mm))
            continue

        if line.startswith("|"):
            table_lines = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                table_lines.append(lines[index].strip())
                index += 1
            story.append(build_table(table_lines, available_width))
            story.append(Spacer(1, 3 * mm))
            continue

        if line.startswith("# "):
            story.append(Paragraph(inline_markup(line[2:].strip()), styles["GuideTitle"]))
            index += 1
            continue
        if line.startswith("## "):
            story.append(Paragraph(inline_markup(line[3:].strip()), styles["GuideH2"]))
            index += 1
            continue
        if line.startswith("### "):
            story.append(Paragraph(inline_markup(line[4:].strip()), styles["GuideH3"]))
            index += 1
            continue
        if line.strip() == "---":
            story.append(HRFlowable(width="100%", thickness=0.8, color=RUST, spaceBefore=2, spaceAfter=5))
            index += 1
            continue
        if line.startswith("> "):
            quote_lines = []
            while index < len(lines) and lines[index].startswith("> "):
                quote_lines.append(lines[index][2:].strip())
                index += 1
            quote = Paragraph(" ".join(inline_markup(part) for part in quote_lines), styles["GuideQuote"])
            block = Table([[quote]], colWidths=[available_width])
            block.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), PALE),
                ("BOX", (0, 0), (-1, -1), 0.5, GRID),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]))
            story.extend([block, Spacer(1, 3 * mm)])
            continue
        if re.match(r"^-\s+", line) or re.match(r"^\d+\.\s+", line):
            ordered = bool(re.match(r"^\d+\.\s+", line))
            items = []
            while index < len(lines):
                current = lines[index].strip()
                match = re.match(r"^(?:-\s+|\d+\.\s+)(.+)$", current)
                if not match:
                    break
                item = Paragraph(inline_markup(match.group(1)), styles["GuideBullet"])
                items.append(ListItem(item, leftIndent=10))
                index += 1
            story.append(ListFlowable(
                items,
                bulletType="1" if ordered else "bullet",
                start="1" if ordered else "\u2022",  # a fixed "1" made every bullet read "1"
                bulletFontName="Helvetica",
                bulletFontSize=8,
                bulletColor=RUST,
                leftIndent=14,
                bulletOffsetY=1,
                spaceAfter=2 * mm,
            ))
            continue

        paragraph_lines = [line.strip()]
        index += 1
        while index < len(lines):
            current = lines[index].rstrip()
            if (
                not current.strip()
                or current.startswith(("# ", "## ", "### ", "> ", "|", "```"))
                or current.strip() == "---"
                or re.match(r"^(?:-\s+|\d+\.\s+)", current.strip())
            ):
                break
            paragraph_lines.append(current.strip())
            index += 1
        text = " ".join(paragraph_lines)
        style = styles["GuideMeta"] if text.startswith("**Prepared:**") or text.startswith("**Status:**") else styles["GuideBody"]
        story.append(Paragraph(inline_markup(text), style))

    return story


def draw_footer(canvas, document, footer_label: str) -> None:
    canvas.saveState()
    page_width, _ = A4
    canvas.setStrokeColor(GRID)
    canvas.setLineWidth(0.5)
    canvas.line(18 * mm, 15 * mm, page_width - 18 * mm, 15 * mm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#59666B"))
    canvas.drawString(18 * mm, 10 * mm, footer_label)
    canvas.drawRightString(page_width - 18 * mm, 10 * mm, str(document.page))
    canvas.restoreState()


def main() -> None:
    parser = argparse.ArgumentParser(description="Render a Markdown thesis document as PDF.")
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument(
        "--title",
        default="Tactile-Aware Robot-to-Human Handover: Beginner's Study Guide",
    )
    parser.add_argument(
        "--footer",
        default="Tactile-Aware Robot-to-Human Handover | Study Guide",
    )
    args = parser.parse_args()
    source_path = args.source.resolve()
    output_path = args.output.resolve()

    if not source_path.exists():
        raise FileNotFoundError(f"Markdown source not found: {source_path}")
    page_width, _ = A4
    margin = 18 * mm
    document = SimpleDocTemplate(
        str(output_path), pagesize=A4,
        rightMargin=margin, leftMargin=margin,
        topMargin=17 * mm, bottomMargin=21 * mm,
        title=args.title,
        author="",
    )
    source_lines = source_path.read_text(encoding="utf-8").splitlines()
    story = parse_markdown(source_lines, page_width - 2 * margin)
    footer = lambda canvas, doc: draw_footer(canvas, doc, args.footer)
    document.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"PDF generated: {output_path}")


if __name__ == "__main__":
    main()