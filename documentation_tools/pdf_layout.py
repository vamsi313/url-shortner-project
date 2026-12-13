"""Build the QuickLink study book from authored lessons and exact source excerpts.

Run from the repository root: python documentation_tools/build_guides.py
This reads source code only. It never connects to PostgreSQL or modifies the app.
"""
from pathlib import Path
import hashlib
import html
import json
import re
import textwrap
from collections import Counter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, Table, TableStyle, Spacer, Preformatted, Flowable

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output' / 'pdf'
OUT.mkdir(parents=True, exist_ok=True)
TMP = ROOT / 'tmp' / 'pdfs'
TMP.mkdir(parents=True, exist_ok=True)
FONT = Path('C:/Windows/Fonts')
for name, filename in [('Body','arial.ttf'),('Bold','arialbd.ttf'),('Italic','ariali.ttf'),('Code','consola.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(FONT / filename)))
pdfmetrics.registerFontFamily('Body', normal='Body', bold='Bold', italic='Italic', boldItalic='Bold')

BLUE = colors.HexColor('#2563eb')
NAVY = colors.HexColor('#14233d')
MUTED = colors.HexColor('#53677f')
LIGHT = colors.HexColor('#eef4ff')
LINE = colors.HexColor('#dfe8f4')
W, H = A4
LEFT = 47
WIDTH = W - 2*LEFT
STYLES = {
    'body': ParagraphStyle('body',fontName='Body',fontSize=11.2,leading=16.4,textColor=NAVY,spaceAfter=8),
    'small': ParagraphStyle('small',fontName='Body',fontSize=8.2,leading=11,textColor=MUTED,spaceAfter=6),
    'h2': ParagraphStyle('h2',fontName='Bold',fontSize=12,leading=16.2,textColor=BLUE,spaceBefore=7,spaceAfter=6),
    'title': ParagraphStyle('title',fontName='Bold',fontSize=24,leading=29,textColor=NAVY,spaceAfter=14),
    'cell': ParagraphStyle('cell',fontName='Body',fontSize=9.2,leading=12.8,textColor=NAVY),
    'code': ParagraphStyle('code',fontName='Code',fontSize=8.2,leading=10.7,textColor=NAVY,leftIndent=8,rightIndent=8,spaceBefore=3,spaceAfter=4),
}
PAGES=[]
SNIPPETS=[]

def clean(text):
    return text.replace('\u2192',' -> ').replace('\u2265','>=').replace('\u00b7',' / ').replace('\u2011','-').replace('\u2013','-').replace('\u2014',' - ').replace('\u2018',"'").replace('\u2019',"'").replace('\u201c','"').replace('\u201d','"').replace('\u2026','...')

def rich(text):
    text=html.escape(clean(str(text)))
    text=re.sub(r'`([^`]+)`',r'<font name="Code">\1</font>',text)
    text=re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',text)
    text=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',r'<link href="\2" color="#2563eb">\1</link>',text)
    return text

def p(text,style='body'):
    return Paragraph(rich(text),STYLES[style])

def source(path,start=None,end=None,max_lines=None):
    """Include exact source lines, with optional endpoints and numbered provenance."""
    full=ROOT/path
    assert full.is_file(),path
    assert full.name != 'application.properties', 'Never quote local credentials.'
    lines=full.read_text(encoding='utf-8').splitlines()
    a=0
    if start is not None:
        a=next(i for i,line in enumerate(lines) if start in line)
    b=len(lines)
    if end is not None:
        b=next(i for i in range(a+1,len(lines)) if end in lines[i])
    if max_lines is not None:b=min(b,a+max_lines)
    body='\n'.join(lines[a:b])
    body=textwrap.dedent(body).rstrip()
    SNIPPETS.append({'path':path,'first_line':a+1,'last_line':b,'sha256':hashlib.sha256(full.read_bytes()).hexdigest()})
    return ('code',body,f'{path} | lines {a+1}-{b}; excerpt')

def code(text,label='Teaching example - not an additional source file'):
    return ('code',textwrap.dedent(text).strip(),label)

def table(headers,rows,widths=None):return ('table',headers,rows,widths)
def diagram(kind):return ('diagram',kind)
def note(title,text):return ('note',title,text)
def heading(text):return ('h2',text)
def bullets(*texts):return ('bullets',texts)
def page(section,title,*blocks):
    PAGES.append({'section':section,'title':title,'blocks':blocks})

class Diagram(Flowable):
    def __init__(self,kind):
        super().__init__();self.kind=kind;self.width=WIDTH;self.height=160
    def draw(self):
        c=self.canv
        def box(x,y,w,h,title,sub=''):
            c.setFillColor(LIGHT);c.setStrokeColor(LINE);c.roundRect(x,y,w,h,8,fill=1,stroke=1)
            c.setFillColor(NAVY);c.setFont('Bold',9);c.drawCentredString(x+w/2,y+h-19,title)
            c.setFillColor(MUTED);c.setFont('Body',7.5)
            for i,line in enumerate(sub.split('|')):c.drawCentredString(x+w/2,y+h-34-i*11,line)
        def arrow(x1,y1,x2,y2):
            c.setStrokeColor(BLUE);c.setLineWidth(1.2);c.line(x1,y1,x2,y2)
            import math
            angle=math.atan2(y2-y1,x2-x1)
            for turn in [-.5,.5]:c.line(x2,y2,x2-6*math.cos(angle+turn),y2-6*math.sin(angle+turn))
        if self.kind=='architecture':
            for i,(title,sub) in enumerate([('React','Form + Fetch API'),('Controller','HTTP requests'),('Service','Validate + code'),('Repository','JPA + PostgreSQL')]):
                box(i*127,91,116,55,title,sub)
                if i<3:arrow(i*127+117,118,i*127+126,118)
            box(190,5,160,58,'PostgreSQL: urls','original_url + short_code|+ id + created_at')
            arrow(439,90,350,34)
            c.setFillColor(MUTED);c.setFont('Body',8);c.drawString(3,61,'One table. No Redis. No login or JWT is required in this application.')
        elif self.kind=='database':
            box(0,89,158,58,'Original address','https://example.com/long/path')
            box(195,89,142,58,'urls table','id + original_url|+ short_code + created_at')
            box(372,89,129,58,'Short address','backend.example/abc123')
            arrow(159,119,194,119);arrow(338,119,371,119)
            box(83,5,336,58,'Unique short_code column','The database blocks duplicate codes.|The service can retry a collision.')
        elif self.kind=='workflow':
            box(0,92,145,55,'Browser','Open /abc123')
            box(178,92,145,55,'Spring Boot','Find saved destination')
            box(356,92,145,55,'PostgreSQL','Read urls by short_code')
            arrow(146,120,177,120);arrow(324,120,355,120)
            box(95,5,310,59,'302 response + Location header','The browser opens the original destination.|React is not part of the redirect request.')
            arrow(251,91,251,65)
        elif self.kind=='deployment':
            box(0,92,145,55,'Browser','React runs here')
            box(178,92,145,55,'Vercel','Serves HTML, CSS and JS')
            box(356,92,145,55,'Render API','Spring Boot in Docker')
            arrow(146,120,177,120);arrow(75,91,356,91)
            box(347,3,154,61,'Render PostgreSQL','url_shortener schema|urls table')
            arrow(429,91,429,65)
            box(0,4,270,58,'GitHub main branch','Vercel builds frontend; Render builds Docker')
        else:raise ValueError(self.kind)


def block_flowables(block):
    if isinstance(block,str):return [p(block)]
    kind=block[0]
    if kind=='toc':
        rows=[]
        for number,title in block[1]:
            label=Paragraph(f'<link href="#page-{number}">{html.escape(clean(title))}</link>',STYLES['small'])
            rows.append([label,str(number)])
        t=Table(rows,colWidths=[WIDTH-30,30],hAlign='LEFT')
        t.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),'Body'),('FONTSIZE',(0,0),(-1,-1),8.7),('TEXTCOLOR',(0,0),(-1,-1),MUTED),('ALIGN',(1,0),(1,-1),'RIGHT'),('TOPPADDING',(0,0),(-1,-1),1),('BOTTOMPADDING',(0,0),(-1,-1),1),('LEFTPADDING',(0,0),(-1,-1),0),('RIGHTPADDING',(0,0),(-1,-1),0)]))
        return [t]
    if kind=='h2':return [p(block[1],'h2')]
    if kind=='bullets':return [Paragraph('&#8226; '+rich(t),STYLES['body']) for t in block[1]]
    if kind=='diagram':return [Diagram(block[1]),Spacer(1,9)]
    if kind=='code':
        raw=clean(block[1]);wrapped=[]
        for line in raw.splitlines():
            if not line:wrapped.append('');continue
            chunks=textwrap.wrap(line,width=100,initial_indent='',subsequent_indent='    ',replace_whitespace=False,drop_whitespace=False,break_long_words=True,break_on_hyphens=False)
            wrapped.extend(chunks or [''])
        pre=Preformatted('\n'.join(wrapped),STYLES['code'])
        t=Table([[pre]],colWidths=[WIDTH],hAlign='LEFT')
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#f4f7fb')),('BOX',(0,0),(-1,-1),.5,LINE),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8)]))
        return [p(block[2],'small'),t,Spacer(1,9)]
    if kind=='note':
        t=Table([[p(block[1],'h2')],[p(block[2])]],colWidths=[WIDTH])
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),LIGHT),('LINEBEFORE',(0,0),(0,-1),3,BLUE),('LEFTPADDING',(0,0),(-1,-1),12),('RIGHTPADDING',(0,0),(-1,-1),12),('TOPPADDING',(0,0),(-1,0),3),('BOTTOMPADDING',(0,-1),(-1,-1),4)]))
        return [t,Spacer(1,9)]
    if kind=='table':
        _,headers,rows,widths=block
        data=[[Paragraph('<b>'+rich(h)+'</b>',STYLES['cell']) for h in headers]]
        data += [[Paragraph(rich(x),STYLES['cell']) for x in row] for row in rows]
        t=Table(data,colWidths=[WIDTH*x for x in widths] if widths else [WIDTH/len(headers)]*len(headers),hAlign='LEFT')
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),LIGHT),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f8fafc')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.7,LINE),('BOTTOMPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8)]))
        return [t,Spacer(1,10)]
    raise ValueError(kind)
