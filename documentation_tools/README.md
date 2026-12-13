# Build the learning guides

The two JSON manuscripts contain the authored lessons. Source blocks select excerpts from the real application files by anchors; captions record paths and lines. `pdf_layout.py` supplies the shared ReportLab design and vector diagrams.

```powershell
python documentation_tools/build_guides.py
python documentation_tools/verify_guides.py
```

Dependencies: Python, reportlab, pypdf, pymupdf, Pillow, and Poppler for PNG review. The layout uses Arial and Consolas from Windows Fonts. Outputs are in output/pdf; preview files are in ignored tmp/pdfs. Actual application.properties is never included as an excerpt.
