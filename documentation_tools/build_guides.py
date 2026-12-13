"""Build the current-source study book and deployment report.

Run from the project root: python documentation_tools/build_guides.py
Reads source and public verification records only; never connects to a database.
"""
from pathlib import Path
import json
import pdf_layout as layout

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "pdf"
TMP = ROOT / "tmp" / "pdfs"


def resolve_block(block):
    if isinstance(block, list) and block[0] == "source":
        _, path, arguments, keywords = block
        return layout.source(path, *arguments, **keywords)
    if isinstance(block, list) and block[0] == "code" and len(block) == 2:
        return ["code", block[1], "Teaching example - not an additional source file"]
    if isinstance(block, list) and block[0] == "table" and len(block) == 3:
        return [*block, None]
    return block


def write_document(pages, filename, label):
    from reportlab.pdfgen import canvas
    metrics = []
    markdown = ["# QuickLink - " + label, "Student edition / 13 December 2026", ""]
    output = OUT / filename
    pdf = canvas.Canvas(str(output), pagesize=layout.A4, pageCompression=1)
    pdf.setTitle("QuickLink - " + label)
    pdf.setAuthor("QuickLink Project Learning Material")
    sections = set()

    for number, page in enumerate(pages, 1):
        pdf.setFillColor(layout.colors.white)
        pdf.rect(0, 0, layout.W, layout.H, fill=1, stroke=0)
        pdf.setFillColor(layout.BLUE)
        pdf.rect(0, layout.H - 7, layout.W, 7, fill=1, stroke=0)
        pdf.setFont("Bold", 8)
        pdf.drawString(layout.LEFT, layout.H - 38, "QUICKLINK / STUDENT EDITION")
        pdf.setFillColor(layout.MUTED)
        pdf.setFont("Body", 8)
        pdf.drawRightString(layout.W - layout.LEFT, layout.H - 38, "13 DECEMBER 2026")
        pdf.setStrokeColor(layout.LINE)
        pdf.line(layout.LEFT, 46, layout.W - layout.LEFT, 46)
        pdf.setFont("Body", 7.5)
        pdf.drawString(layout.LEFT, 31, layout.clean(page["section"]))
        pdf.drawRightString(layout.W - layout.LEFT, 31, f"{number:02d} / {len(pages):02d}")

        bookmark = f"page-{number}"
        pdf.bookmarkPage(bookmark)
        if page["section"] not in sections:
            pdf.addOutlineEntry(page["section"], bookmark, level=0, closed=False)
            sections.add(page["section"])
        pdf.addOutlineEntry(page["title"], bookmark, level=1, closed=False)

        flowables = [layout.p(page["section"].upper(), "small"), layout.p(page["title"], "title")]
        for block in page["blocks"]:
            flowables.extend(layout.block_flowables(block))

        measured = []
        for flowable in flowables:
            _, height = flowable.wrap(layout.WIDTH, layout.H)
            total = height + getattr(flowable, "spaceBefore", 0) + getattr(flowable, "spaceAfter", 0)
            measured.append((flowable, total))
        needed = sum(height for _, height in measured)
        available = layout.H - 137
        if needed > available:
            raise ValueError(f"Page {number}: {page['title']} needs {needed:.1f}pt; limit {available:.1f}pt")

        y = layout.H - 67
        for flowable, _ in measured:
            y -= getattr(flowable, "spaceBefore", 0)
            _, height = flowable.wrap(layout.WIDTH, layout.H)
            y -= height
            flowable.drawOn(pdf, layout.LEFT, y)
            y -= getattr(flowable, "spaceAfter", 0)

        page_text = " ".join(str(block) for block in page["blocks"])
        metrics.append({"page": number, "title": page["title"], "content_height": round(needed, 1),
                        "words": len(page_text.split())})
        markdown.extend([f"\n## Page {number}: {page['title']}", ""])
        for block in page["blocks"]:
            if isinstance(block, str):
                markdown.extend([block, ""])
            elif block[0] == "code":
                markdown.extend([block[2], "```", block[1], "```", ""])
            elif block[0] == "h2":
                markdown.extend(["### " + block[1], ""])
            elif block[0] == "bullets":
                markdown.extend(["- " + value for value in block[1]])
            elif block[0] == "note":
                markdown.extend(["> **" + block[1] + "** " + block[2], ""])
            elif block[0] == "table":
                markdown.extend(["| " + " | ".join(block[1]) + " |",
                                 "| " + " | ".join(["---"] * len(block[1])) + " |"])
                markdown.extend(["| " + " | ".join(map(str, row)) + " |" for row in block[2]])
                markdown.append("")
            elif block[0] == "toc":
                markdown.extend([f"- Page {entry[0]}: {entry[1]}" for entry in block[1]])
            elif block[0] == "diagram":
                markdown.append("[Vector diagram: " + block[1] + "]")
        pdf.showPage()
    pdf.save()
    source_path = output.with_suffix(".md")
    if filename == "QuickLink_Complete_Study_Guide.pdf":
        source_path = OUT / "QuickLink_Study_Guide_Source.md"
    source_path.write_text("\n".join(markdown), encoding="utf-8")
    print(f"Built {len(pages)} pages: {filename}")
    return metrics


def load_pages(filename):
    pages = json.loads((Path(__file__).parent / filename).read_text(encoding="utf-8"))
    failures = []
    for page in pages:
        blocks = []
        for block in page["blocks"]:
            try:
                blocks.append(resolve_block(block))
            except (StopIteration, FileNotFoundError) as error:
                failures.append(page["title"] + ": " + repr(block))
        page["blocks"] = blocks
    if failures:
        raise ValueError("Source anchors require revision:\n" + "\n".join(failures))
    return pages


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    study = load_pages("study_lessons.json")
    assert 1 <= len(study) <= 50
    metrics = write_document(study, "QuickLink_Complete_Study_Guide.pdf", "Complete Project Study Guide")
    if (Path(__file__).parent / "deployment_lessons.json").exists():
        deployment = load_pages("deployment_lessons.json")
        assert len(deployment) <= 10
        write_document(deployment, "QuickLink_Deployment_Guide.pdf", "Online Deployment Report")
    (OUT / "Study_Guide_Source_Manifest.json").write_text(
        json.dumps(layout.SNIPPETS, indent=2), encoding="utf-8")
    (TMP / "readable_layout_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")


if __name__ == "__main__":
    build()
