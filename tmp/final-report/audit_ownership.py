from pathlib import Path
from zipfile import ZipFile
from lxml import etree
from docx import Document
from pypdf import PdfReader
import hashlib,re,posixpath,json
root=Path.cwd();out=root/'output/final-report';tmp=root/'tmp/final-report'
p=out/'2026-Y2-S1-MTR-02_Final_Report.docx';pdf=out/'2026-Y2-S1-MTR-02.pdf'
d=Document(p);r=PdfReader(pdf)
full=' '.join(' '.join(x.extract_text() or '' for x in r.pages).split())
assert len(r.pages)==20,len(r.pages)
assert len(d.sections)==10,len(d.sections)
assert len(d.inline_shapes)==13
assert len([x for x in d.paragraphs if re.match(r'Figure [0-9]+[.]',x.text)])==12
assert len([x for x in d.paragraphs if re.match(r'\[[0-9]+\]',x.text)])==10
assert all(('FR%02d'%n) in full for n in range(1,13))
assert all(x in full for x in ['IT25100565','IT25100604','IT25100689','IT25100885','IT25101235'])
assert 'Register a citizen account and verify its contact details.' in full
assert not re.search(r'\b(?:TODO|TBD|PLACEHOLDER|Surefire|CSRF|referral|referrals|Appendix)\b',full,re.I)
assert all(x not in (tmp/'draw_er_simple.py').read_text(encoding='utf-8') for x in ['DirectorReviewReferral','PublicAnnouncement','SystemMaintenance','ApplicationFeeSettings'])
with ZipFile(p) as z:
 rel=etree.fromstring(z.read('word/_rels/document.xml.rels'));ids={x.get('Id') for x in rel}
 xml=etree.fromstring(z.read('word/document.xml'));rn='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
 assert all(v in ids for x in xml.iter() for a,v in x.attrib.items() if a.startswith(rn))
 assert all(posixpath.normpath('word/'+x.get('Target')) in z.namelist() for x in rel if x.get('TargetMode')!='External')
 media={hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/')}
 for name in ['provided-usecases-citizen.png','provided-usecases-staff.png']:
  assert hashlib.sha256((tmp/name).read_bytes()).hexdigest() in media
 paragraphs_after_tables=xml.xpath('//w:tbl/following-sibling::w:p[1]',namespaces={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'})
source=Path(r'D:\SLIIT\Year 02\Semester 01\SE\Project\Final Report\2026-Y2-S1-MTR-02_nusla.docx')
assert hashlib.sha256(source.read_bytes()).hexdigest()=='38d106265310c52e50532c460cbe0a89b24e142a1c6bb6d94cd3871191a5fc04'
(tmp/'simplified_report_text.txt').write_text(full,encoding='utf-8')
print('PASS: 20 pages, required sections, 12 functional requirements, five reflection rows, 12 figures, 10 references, valid document relationships.')
print('PASS: supplied use-case images embedded unchanged; extra referral and operations details removed; original template preserved.')
print(json.dumps({'docx_bytes':p.stat().st_size,'pdf_bytes':pdf.stat().st_size,'docx_sha256':hashlib.sha256(p.read_bytes()).hexdigest()},indent=2))

# Confirm the approved allocation and preserve the unchanged reflection.
expected={
'Weerakoon W M Y B':'Biometric and Appointment Management',
'Dharshan S':'Citizen Support and Service Management',
'Jeniviya G A':'Citizen Application Management',
'Rithika R K':'Document Renewal and Delivery Management',
'Marickar A A A':'Verification and Approval Management'}
allocation=next(t for t in d.tables if [c.text for c in t.rows[0].cells]==['Member and student ID','Major function'])
for row in allocation.rows[1:]:
 name=row.cells[0].text.splitlines()[0]
 assert row.cells[1].text==expected[name],(name,row.cells[1].text)
assert 'Each member was responsible for one major function. All minor functions were common responsibilities shared among all five team members.' in full
before=Document(tmp/'before_owner_update.docx')
def reflection(document):
 return next([c.text for c in row.cells] for t in document.tables if len(t.columns)==4 for row in t.rows if row.cells[0].text.startswith('Marickar'))
assert reflection(before)==reflection(d),'Marickar reflection was changed'
feature=next(t for t in d.tables if t.cell(0,0).text=='Major function')
assert {row.cells[0].text for row in feature.rows[1:]}==set(expected.values())
print('PASS: exact five major-function titles, shared-minor statement and unchanged Marickar reflection.')
