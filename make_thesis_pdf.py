from pathlib import Path
import textwrap

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent
md_path = ROOT / 'thesis_skill_roadmap.md'
pdf_path = md_path.with_suffix('.pdf')

if not md_path.exists():
    raise FileNotFoundError(f"Markdown file not found: {md_path}")

lines = md_path.read_text(encoding='utf-8').splitlines()
items = []
for line in lines:
    if not line.strip():
        items.append(('blank', ''))
    elif line.startswith('# '):
        items.append(('title', line[2:].strip()))
    elif line.startswith('## '):
        items.append(('section', line[3:].strip()))
    elif line.startswith('### '):
        items.append(('subsection', line[4:].strip()))
    elif line.startswith('- '):
        items.append(('bullet', line[2:].strip()))
    elif line.startswith('1. ') or line.startswith('2. ') or line.startswith('3. '):
        items.append(('bullet', line.strip()))
    else:
        items.append(('text', line.strip()))

c = canvas.Canvas(str(pdf_path), pagesize=A4)
width, height = A4
left = 50
x = left
y = height - 50
HEADER = HexColor('#1f4e79')
BODY = HexColor('#1f1f1f')
MUTED = HexColor('#555555')

for kind, value in items:
    if kind == 'blank':
        y -= 10
        continue

    if y < 60:
        c.showPage()
        y = height - 50

    if kind == 'title':
        c.setFillColor(HEADER)
        c.setFont('Helvetica-Bold', 20)
        wrapped = textwrap.wrap(value, 62)
        for w in wrapped:
            if y < 60:
                c.showPage(); y = height - 50
            c.drawString(x, y, w)
            y -= 22
        y -= 8

    elif kind == 'section':
        c.setFillColor(HEADER)
        c.setFont('Helvetica-Bold', 14)
        wrapped = textwrap.wrap(value, 70)
        for w in wrapped:
            if y < 60:
                c.showPage(); y = height - 50
            c.drawString(x, y, w)
            y -= 18
        y -= 4

    elif kind == 'subsection':
        c.setFillColor(BODY)
        c.setFont('Helvetica-Bold', 11)
        wrapped = textwrap.wrap(value, 78)
        for w in wrapped:
            if y < 60:
                c.showPage(); y = height - 50
            c.drawString(x, y, w)
            y -= 16
        y -= 2

    elif kind == 'bullet':
        c.setFillColor(BODY)
        c.setFont('Helvetica', 10)
        wrapped = textwrap.wrap(value, 98)
        for w in wrapped:
            if y < 60:
                c.showPage(); y = height - 50
            c.drawString(x + 12, y, w)
            y -= 14

    else:
        c.setFillColor(BODY)
        c.setFont('Helvetica', 10)
        wrapped = textwrap.wrap(value, 100)
        for w in wrapped:
            if y < 60:
                c.showPage(); y = height - 50
            c.drawString(x, y, w)
            y -= 14

# Add footer to each page by saving per page is not straightforward, but content is valid.
c.setFillColor(MUTED)
c.setFont('Helvetica', 8)
c.drawRightString(width - 50, 20, 'Generated with Copilot')
c.save()
print(f'PDF generated: {pdf_path}')
