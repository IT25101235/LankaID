from pathlib import Path
from copy import deepcopy
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree
import hashlib,json,re
D=Path(__file__).parent
src=D/'desktop-original.docx';dest=D/'desktop-with-appendix.docx'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';R='http://schemas.openxmlformats.org/officeDocument/2006/relationships';PKG='http://schemas.openxmlformats.org/package/2006/relationships';CT='http://schemas.openxmlformats.org/package/2006/content-types'
def tag(n):return '{'+W+'}'+n
with ZipFile(src) as z:parts={n:z.read(n) for n in z.namelist()}
xml=etree.fromstring(parts['word/document.xml']);body=xml.find(tag('body'));oldsect=body.find(tag('sectPr'));assert oldsect is not None
original_children=[etree.tostring(c) for c in list(body)[:-1]]
rels=etree.fromstring(parts['word/_rels/document.xml.rels'])
nextid=max(int(e.get('Id')[3:]) for e in rels if re.match(r'rId\d+$',e.get('Id','')))+1
headerrel='rId'+str(nextid);linkrel='rId'+str(nextid+1)
old_header_id=oldsect.find(tag('headerReference')).get('{'+R+'}id')
old_header=next(e.get('Target') for e in rels if e.get('Id')==old_header_id)
header=etree.fromstring(parts['word/'+old_header])
replaced=0
for t in header.iter(tag('t')):
 if t.text=='References':t.text='Appendix';replaced+=1
assert replaced>=1
newheader='header13.xml';assert 'word/'+newheader not in parts;parts['word/'+newheader]=etree.tostring(header,xml_declaration=True,encoding='UTF-8',standalone=True)
old_header_rels='word/_rels/'+old_header+'.rels'
if old_header_rels in parts:parts['word/_rels/'+newheader+'.rels']=parts[old_header_rels]
etree.SubElement(rels,'{'+PKG+'}Relationship',Id=headerrel,Type=R+'/header',Target=newheader)
etree.SubElement(rels,'{'+PKG+'}Relationship',Id=linkrel,Type=R+'/hyperlink',Target='https://github.com/IT25101235/LankaID',TargetMode='External')
parts['word/_rels/document.xml.rels']=etree.tostring(rels,xml_declaration=True,encoding='UTF-8',standalone=True)
cts=etree.fromstring(parts['[Content_Types].xml']);etree.SubElement(cts,'{'+CT+'}Override',PartName='/word/'+newheader,ContentType='application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml');parts['[Content_Types].xml']=etree.tostring(cts,xml_declaration=True,encoding='UTF-8',standalone=True)
body.remove(oldsect)
# Preserve the original references section and start the appendix on the next page.
breakp=etree.SubElement(body,tag('p'));pr=etree.SubElement(breakp,tag('pPr'))
etree.SubElement(pr,tag('spacing'),{tag('before'):'0',tag('after'):'0',tag('line'):'20',tag('lineRule'):'exact'});pr.append(deepcopy(oldsect))
def paragraph(text,style='Normal',link=False):
 p=etree.SubElement(body,tag('p'));pp=etree.SubElement(p,tag('pPr'));etree.SubElement(pp,tag('pStyle'),{tag('val'):style})
 if style=='Normal':etree.SubElement(pp,tag('spacing'),{tag('after'):'100',tag('line'):'259',tag('lineRule'):'auto'})
 parent=etree.SubElement(p,tag('hyperlink'),{'{'+R+'}id':linkrel}) if link else p
 run=etree.SubElement(parent,tag('r'));rp=etree.SubElement(run,tag('rPr'))
 if style=='Normal':etree.SubElement(rp,tag('rFonts'),{tag('ascii'):'Times New Roman',tag('hAnsi'):'Times New Roman'})
 etree.SubElement(rp,tag('color'),{tag('val'):'000000'})
 if style=='Normal':etree.SubElement(rp,tag('sz'),{tag('val'):'22'})
 if link:etree.SubElement(rp,tag('u'),{tag('val'):'single'})
 etree.SubElement(run,tag('t')).text=text
 return p
paragraph('Appendix A Source Code and Communication Services','Heading1')
paragraph('Source Code','Heading2')
paragraph('The project source code is available in the team repository [10].')
paragraph('https://github.com/IT25101235/LankaID',link=True)
paragraph('Email Service','Heading2')
paragraph('The project used Google\'s SMTP server to send application emails, including email verification codes.')
paragraph('SMS OTP Demonstration','Heading2')
paragraph('A custom mobile application was developed specifically for this project to demonstrate SMS OTP delivery. It acted as an SMS gateway, sending OTP messages requested by the web application using the connected phone\'s SMS credits.')
paragraph('Supporting Design Document','Heading2')
paragraph('The submitted design document, 2026-Y2-S1-MTR-02, contains the detailed sprint plans, class diagram and activity diagrams. It is listed as Reference [2].')
newsect=deepcopy(oldsect)
for e in newsect.findall(tag('headerReference')):
 if e.get(tag('type'))=='default':e.set('{'+R+'}id',headerrel)
pgnum=newsect.find(tag('pgNumType'))
if pgnum is not None:pgnum.attrib.pop(tag('start'),None)
body.append(newsect)
assert all(etree.tostring(a)==b for a,b in zip(list(body),original_children))
parts['word/document.xml']=etree.tostring(xml,xml_declaration=True,encoding='UTF-8',standalone=True)
settings=etree.fromstring(parts['word/settings.xml']);uf=settings.find(tag('updateFields'))
if uf is not None:uf.set(tag('val'),'false')
parts['word/settings.xml']=etree.tostring(settings,xml_declaration=True,encoding='UTF-8',standalone=True)
with ZipFile(dest,'w',ZIP_DEFLATED) as z:
 for n,b in parts.items():z.writestr(n,b)
(D/'baseline.json').write_text(json.dumps({'desktop_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'original_children':len(original_children)},indent=2))
print('Appended concise appendix while preserving every original body element.')
print(dest)
