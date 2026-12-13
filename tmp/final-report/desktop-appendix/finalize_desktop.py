from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree
from docx import Document
from pypdf import PdfReader
import hashlib,json
D=Path(__file__).parent
base=D/'desktop-with-appendix.docx';wordfile=D/'word-refreshed-desktop.docx';dest=D/'desktop-final.docx'
with ZipFile(base) as b,ZipFile(wordfile) as w:
 parts={n:b.read(n) for n in b.namelist()}
 def relationships(z):return {e.get('Id'):(e.get('Type'),e.get('Target'),e.get('TargetMode')) for e in etree.fromstring(z.read('word/_rels/document.xml.rels'))}
 br,wr=relationships(b),relationships(w);reverse={v:k for k,v in br.items()}
 x=etree.fromstring(w.read('word/document.xml'));rn='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
 for e in x.iter():
  for a,v in list(e.attrib.items()):
   if a.startswith(rn) and v in wr:
    if wr[v] not in reverse:raise ValueError('Unmapped Word relationship '+str(wr[v]))
    e.set(a,reverse[wr[v]])
 parts['word/document.xml']=etree.tostring(x,xml_declaration=True,encoding='UTF-8',standalone=True)
with ZipFile(dest,'w',ZIP_DEFLATED) as z:
 for n,data in parts.items():z.writestr(n,data)
a=Document(D/'desktop-original.docx');b=Document(dest)
assert [p.text for p in b.paragraphs[:len(a.paragraphs)]]==[p.text for p in a.paragraphs],'Original report paragraphs changed'
assert [[[c.text for c in row.cells] for row in t.rows] for t in a.tables]==[[[c.text for c in row.cells] for row in t.rows] for t in b.tables],'Original tables changed'
assert len(b.sections)==len(a.sections)+1
with ZipFile(D/'desktop-original.docx') as original,ZipFile(dest) as final:
 editable={'word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml','word/settings.xml'}
 assert all(original.read(n)==final.read(n) for n in original.namelist() if n not in editable),'Original formatting or package parts changed'
r=PdfReader(D/'desktop-with-appendix.pdf');before=PdfReader(D/'desktop-original.pdf')
assert len(r.pages)==len(before.pages)+1,(len(before.pages),len(r.pages))
assert len(r.pages)<=25,len(r.pages)
last=r.pages[-1].extract_text();assert 'Appendix A Source Code and Communication Services' in ' '.join(last.split())
assert all(s in last for s in ['Google','SMTP','SMS','credits','LankaID','Reference [2]'])
assert 'Appendix A' in r.pages[1].extract_text(),'Contents missing appendix'
print('PASS: all original paragraphs, tables, media and formatting parts preserved.')
print('PASS: contents updated, one appendix page added; total pages:',len(r.pages))
print('Final DOCX SHA256:',hashlib.sha256(dest.read_bytes()).hexdigest())
