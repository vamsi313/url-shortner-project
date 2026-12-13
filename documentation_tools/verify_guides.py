"""Check generated guides without printing or copying private configuration."""
from pathlib import Path
import hashlib
import json
import re
import fitz
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/pdf'
TMP = ROOT / 'tmp/pdfs'

def run():
    report = {'documents': [], 'source_excerpts': 0}
    secrets = []
    config = ROOT / 'backend/src/main/resources/application.properties'
    if config.exists():
        for line in config.read_text(encoding='utf-8').splitlines():
            if '=' in line and not line.lstrip().startswith('#'):
                key, value = line.split('=', 1)
                if key.strip() in ('spring.datasource.password', 'app.admin.password', 'app.jwt.secret'):
                    if value.strip() and not value.strip().startswith('${'):
                        secrets.append(value.strip())
    manifest = json.loads((OUT / 'Study_Guide_Source_Manifest.json').read_text())
    for entry in manifest:
        path = ROOT / entry['path']
        assert path.name != 'application.properties'
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry['sha256'], entry['path']
        assert 0 < entry['first_line'] <= entry['last_line'] <= len(path.read_text(encoding='utf-8').splitlines())
    report['source_excerpts'] = len(manifest)
    for filename, expected in [('QuickLink_Complete_Study_Guide.pdf', 36), ('QuickLink_Deployment_Guide.pdf', 10)]:
        path = OUT / filename
        reader = PdfReader(path)
        doc = fitz.open(path)
        assert len(reader.pages) == expected == len(doc)
        counts, links, bounds = [], 0, []
        all_text = ''
        for index, page in enumerate(doc, 1):
            text = page.get_text()
            all_text += text
            counts.append(len(text.split()))
            assert f'{index:02d} / {expected:02d}' in text, f'Footer {index}'
            assert '\ufffd' not in text and '\u25a0' not in text, f'Missing glyph page {index}'
            links += len(page.get_links())
            for block in page.get_text('dict')['blocks']:
                for line in block.get('lines', []):
                    for span in line.get('spans', []):
                        if not span['text'].strip():
                            continue
                        x0, y0, x1, y1 = span['bbox']
                        if x0 < 30 or x1 > page.rect.width - 25 or y0 < 15 or y1 > page.rect.height - 15:
                            bounds.append({'page': index, 'bbox': [round(v, 1) for v in span['bbox']]})
        assert not bounds, f'Out-of-bounds text: {bounds}'
        for value in secrets:
            assert value not in all_text, 'Private value found in generated PDF'
        assert min(counts) >= 100, f'Sparse page: {min(counts)}'
        assert len(doc.get_toc()) >= expected, 'Missing PDF bookmarks'
        assert links > 0, 'Missing active links'
        report['documents'].append({'file': filename, 'pages': expected, 'words': sum(counts),
            'minimum_page_words': min(counts), 'bookmarks': len(doc.get_toc()),
            'links': links, 'bytes': path.stat().st_size, 'text_bounds_passed': True,
            'private_value_scan_passed': True, 'replacement_glyph_scan_passed': True})
        (TMP / (path.stem + '_extracted.txt')).write_text(all_text, encoding='utf-8')
    for path in list(OUT.glob('*.md')) + list((ROOT / 'documentation_tools').glob('*lessons.json')):
        content = path.read_text(encoding='utf-8')
        for value in secrets:
            assert value not in content, 'Private value found in generated documentation'
    report['source_hashes_passed'] = True
    (OUT / 'Verification_Report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    run()
