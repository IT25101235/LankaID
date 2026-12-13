from pathlib import Path
from copy import deepcopy
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import zipfile, hashlib
ROOT=Path.cwd(); TMP=Path(__file__).parent
SOURCE=Path(r'D:\SLIIT\Year 02\Semester 01\SE\Project\Final Report\2026-Y2-S1-MTR-02_nusla.docx')
FINAL=ROOT/'output/final-report/2026-Y2-S1-MTR-02_Final_Report.docx'
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()=='38d106265310c52e50532c460cbe0a89b24e142a1c6bb6d94cd3871191a5fc04'
doc=Document(SOURCE); body=doc._element.body
sects=[deepcopy(s._sectPr) for s in doc.sections]
sdt=deepcopy(next(e for e in body if e.tag==qn('w:sdt')))
for instruction in sdt.findall('.//'+qn('w:instrText')):instruction.text=' TOC \\o "1-1" \\h \\z '
for e in list(body)[16:]:body.remove(e)
body.append(deepcopy(sects[9]))
if 'Title' not in doc.styles:doc.styles.add_style('Title',WD_STYLE_TYPE.PARAGRAPH)
normal=doc.styles['Normal'];normal.font.name='Times New Roman';normal.font.size=Pt(11);normal.font.color.rgb=RGBColor(0,0,0)
normal.paragraph_format.space_after=Pt(6);normal.paragraph_format.line_spacing=1.08
for name,size in [('Heading 1',16),('Heading 2',14),('Heading 3',12),('Title',14)]:
 s=doc.styles[name];s.font.name='Times New Roman';s.font.size=Pt(size);s.font.color.rgb=RGBColor(0,0,0);s.font.bold=True
 s.paragraph_format.space_before=Pt(9);s.paragraph_format.space_after=Pt(6);s.paragraph_format.keep_with_next=True
p=doc.paragraphs[2];p.style=doc.styles['Title'];p.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER
for i in [2,3,4,5]:
 for r in doc.paragraphs[i].runs:r.font.color.rgb=RGBColor(0,0,0)
def para(text='',size=None):
 previous=doc._element.body[-2] if len(doc._element.body)>1 else None
 p=doc.add_paragraph(text)
 if previous is not None and previous.tag==qn('w:tbl'):p.paragraph_format.space_before=Pt(6)
 if size:
  for r in p.runs:r.font.size=Pt(size)
 return p
def h(text,level=2):return doc.add_paragraph(text,style=f'Heading {level}')
def page(text=None):
 p=doc.add_paragraph();p.paragraph_format.page_break_before=True;p.paragraph_format.space_after=Pt(0);p.paragraph_format.space_before=Pt(0);p.paragraph_format.line_spacing=Pt(1);p.add_run().font.size=Pt(1)
 if text:h(text)
def section_end(index):
 p=doc.add_paragraph();p.paragraph_format.space_after=Pt(0);p.paragraph_format.space_before=Pt(0);p.paragraph_format.line_spacing=Pt(1);p.add_run().font.size=Pt(1);p._p.get_or_add_pPr().append(deepcopy(sects[index]))
def table(headers,rows,widths,size=10):
 t=doc.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 for c,w in zip(t.columns,widths):c.width=Inches(w)
 for c,w,s in zip(t.rows[0].cells,widths,headers):c.width=Inches(w);c.text=s
 rep=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(rep)
 for row in rows:
  for c,w,text in zip(t.add_row().cells,widths,row):c.width=Inches(w);c.text=str(text)
 for ri,row in enumerate(t.rows):
  row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
  for c in row.cells:
   c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER;pr=c._tc.get_or_add_tcPr();borders=OxmlElement('w:tcBorders')
   for edge in ['top','left','bottom','right']:
    e=OxmlElement(f'w:{edge}');e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');borders.append(e)
   pr.append(borders);m=OxmlElement('w:tcMar')
   for edge,val in [('top','65'),('bottom','65'),('left','85'),('right','85')]:
    e=OxmlElement(f'w:{edge}');e.set(qn('w:w'),val);e.set(qn('w:type'),'dxa');m.append(e)
   pr.append(m);shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E7E7E7' if ri==0 else ('F5F5F5' if ri%2==0 else 'FFFFFF'));pr.append(shade)
   for p in c.paragraphs:
    p.paragraph_format.space_after=Pt(0);p.paragraph_format.space_before=Pt(0);p.paragraph_format.line_spacing=1.02
    for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(size);r.font.color.rgb=RGBColor(0,0,0);r.bold=(ri==0)
 return t
def figure(file,caption,width=6.2,height=None):
 p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.space_after=Pt(3);p.paragraph_format.keep_with_next=True
 shape=p.add_run().add_picture(str(file),width=Inches(width))
 if height and shape.height>Inches(height):
  shape.width=int(shape.width*Inches(height)/shape.height);shape.height=Inches(height)
 shape._inline.docPr.set('descr',caption)
 p=para(caption,9.5);p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.space_after=Pt(7)
media=lambda n:TMP/f'yasiru_media/image{n}.png'
body.insert(len(body)-1,sdt)
h('List of Figures',2)
table(['Figure','Title','Page'],[
('1','Citizen and application-officer use cases','4'),
('2','Staff and administration use cases','5'),
('3','Accounts and application ER diagram','6'),
('4','Appointments and support ER diagram','7'),
('5','Login interface','8'),
('6','Application tracking interface','8'),
('7','Appointment booking interface','9'),
('8','Appointment QR pass','9'),
('9','Application verification queue','11'),
('10','Document review and officer decision','11'),
('11','Appointment schedule','12'),
('12','Appointment check-in','12')],[.55,5.35,.6],10)
section_end(1)
h('Introduction',1)
h('Project overview')
para('LankaID is a web-based identity issuing service developed for SE2030 Software Engineering. It brings NIC and passport applications, document review, appointments and citizen support into one system. Citizens can submit information online and follow the progress of their requests, while staff manage the related service tasks [1], [2].')
h('Problem and objectives')
para('Paper-based applications and separate service records can lead to repeated visits, incomplete documents and difficulty checking progress. The project aims to organise these tasks through a shared online portal.')
para('The main objectives are to simplify NIC and passport applications; support document verification and clear officer feedback; manage biometric appointments; provide application tracking and citizen support; and support renewal, replacement and delivery services.')
h('Target users')
table(['User','Main purpose'],[
('Citizen','Register, submit applications, upload documents, make payments, manage appointments and track requests.'),
('NIC and passport officers','Review applications, request corrections, approve or reject requests and manage biometric appointments.'),
('Citizen Service Representative','Handle support tickets, complaints and assisted walk-in appointments.'),
('Identity Service Director','View the dashboard and service reports.'),
('System Administrator','Manage staff and citizen accounts.')],[1.75,4.75],10.5)
h('Scope and limitations')
para('The project covers account access, new NIC and passport applications, document uploads, officer review, payments, appointments, tracking, support, renewals, replacements and delivery or collection. It is an academic prototype. Payment processing and biometric capture are simulated; live government records, physical document printing and external delivery services are outside its scope.')
section_end(2)
h('Requirements',1)
h('Functional requirements')
para('The following requirements summarise the main user functions identified in the project design [2].')
table(['ID','Requirement','User'],[
('FR01','Register a citizen account and verify its contact details. Allow authorised users to log in, log out and recover a forgotten password.','Citizen / staff'),
('FR02','Create, save and submit a NIC or passport application with the required personal information.','Citizen'),
('FR03','Upload supporting documents and update information when corrections are requested.','Citizen'),
('FR04','View application status, officer feedback and important notifications.','Citizen'),
('FR05','Record an application payment and display a payment confirmation.','Citizen'),
('FR06','Book, view, reschedule or cancel a biometric appointment and obtain an appointment pass.','Citizen'),
('FR07','Review applications and supporting documents, approve or reject a request, request corrections and view verification history.','NIC / passport officer'),
('FR08','Manage appointment slots, check in citizens and record biometric completion.','NIC / passport officer'),
('FR09','Submit a ticket or complaint, receive a response and arrange an assisted walk-in visit.','Citizen / CSR'),
('FR10','Request renewal or replacement of a NIC or passport and choose delivery or collection.','Citizen'),
('FR11','Create, update and deactivate staff or citizen accounts according to the administrator role.','Administrator'),
('FR12','Display service summaries through a dashboard and reports.','Director')],[.52,4.65,1.33],10.5)
h('Supporting functions')
para('Supporting functions include contact verification, input validation, reference-number generation, notifications, password recovery and QR appointment passes. These help users complete the main functions and identify their requests.')
page('Nonfunctional requirements and constraints')
table(['Quality','Requirement'],[
('Security and privacy','Protect accounts with passwords and restrict pages and personal documents to authorised users.'),
('Usability','Use clear labels, consistent navigation and helpful validation messages so users can complete forms with minimal confusion.'),
('Reliability','Keep application, payment and appointment records consistent and display a clear message when an operation cannot be completed.'),
('Performance','Retrieve application and appointment information without unnecessary delays during normal prototype use.'),
('Maintainability','Organise the code into separate parts for pages, business rules and database access so changes are easier to manage.'),
('Accessibility','Use readable text, clear form labels and layouts suitable for common browser and screen sizes.')],[1.35,5.15],10.5)
h('Constraints and assumptions')
para('The system is a Java-based web application developed within the semester. Users need internet access and a supported web browser. The application requires a configured database, and email or SMS features depend on the availability of the relevant service.')
para('Users are expected to provide accurate information and readable supporting documents. Staff must review the submitted evidence before making a decision. Appointment availability depends on service-centre capacity.')
para('The prototype uses sample records for demonstration. It does not provide an official government identity service, connect to biometric hardware or settle real banking transactions. Additional integration and deployment work would be required for public use.')
section_end(3)
h('Design',1)
h('Citizen and application-officer use cases')
figure(TMP/'provided-usecases-citizen.png','Figure 1. Citizen and application-officer use-case diagram [2]',width=6.5,height=7.0)
para('The diagram shows account registration, applications, payments, tracking, support, renewal and appointment functions. Officers review applications, record decisions and handle biometric-related tasks.',10.5)
page('Staff and administration use cases')
figure(TMP/'provided-usecases-staff.png','Figure 2. Staff and administration use-case diagram [2]',width=6.5,height=7.0)
para('The staff diagram shows support and walk-in services, dashboard and report access, and account management. Login protects the staff functions.',10.5)
page('Database design for accounts and applications')
para('The database stores related records for users, applications, documents, reviews and delivery. Primary keys identify each record, while foreign keys connect related information. SQL Server is used for database storage [3].')
figure(TMP/'er-accounts-simple.png','Figure 3. ER diagram for accounts and applications',width=6.5,height=5.65)
para('One citizen can submit several applications. Each application has its own supporting documents and review history. Common account information is kept separately from citizen and staff details. NIC and passport details belong to the relevant application.',10.5)
page('Database design for appointments and support')
para('The appointment and support records connect service centres, available slots, payments, attendance and citizen requests.')
figure(TMP/'er-operations-simple.png','Figure 4. ER diagram for appointments and supporting records',width=6.5,height=6.0)
para('A centre provides appointment slots, and appointments record the chosen service and time. Check-in and biometric-completion records support the centre visit. Support requests, payments and notifications keep the related service information together.',10.5)
page('Interface design for login and tracking')
para('The interface uses consistent colours, navigation and labelled fields. These sample-data screenshots from the team draft illustrate the main screens.')
figure(media(7),'Figure 5. Login interface',width=6.1,height=3.0)
para('The login screen provides account access and password recovery. After login, users see the functions available for their role.',10.5)
figure(media(11),'Figure 6. Application tracking interface',width=6.2,height=3.0)
para('The tracking screen displays the application reference, current stage and next action, helping citizens follow their request without visiting the centre.',10.5)
page('Interface design for appointments')
figure(media(13),'Figure 7. Appointment booking interface',width=6.2,height=3.1)
para('Citizens select a centre, date and available time. The screen displays appointment availability and confirms the selected booking.',10.5)
figure(media(12),'Figure 8. Appointment QR pass',width=5.3,height=3.1)
para('The pass shows the appointment details and reference number. Staff can use the QR code or reference number to find the booking during check-in.',10.5)
section_end(4)
h('Implementation',1)
h('Tools and technologies')
para('The system was developed as a Java web application. The following tools support the pages, application logic, database and team development.')
table(['Tool or technology','Use in the project'],[
('Java and Spring Boot [4]','Implement the web application, process requests and manage the main service functions.'),
('Thymeleaf, HTML and CSS [5]','Build forms, dashboards and other pages displayed in the browser.'),
('Tailwind CSS and JavaScript [6]','Provide consistent styling and interactive page behaviour.'),
('SQL Server and Spring Data JPA [3], [4]','Store records and connect the application to the database.'),
('Maven [7]','Manage dependencies and build the application.'),
('ZXing QR library [8]','Generate appointment QR codes.'),
('Git and GitHub','Maintain shared source code and combine team contributions.')],[2.0,4.5],10.5)
h('Key features developed')
table(['Major function','Implemented work'],[
('Citizen Application Management','NIC/passport forms, saved drafts, supporting-document uploads, corrections and status tracking.'),
('Verification and Approval Management','Document verification, application review, approval, rejection, correction requests and verification history.'),
('Biometric and Appointment Management','Appointment slots, booking changes, QR passes, check-in and recorded biometric completion.'),
('Document Renewal and Delivery Management','Renewal and replacement requests, delivery choices, collection and receipt records.'),
('Citizen Support and Service Management','Citizen tickets, complaints, staff responses and assisted walk-in visits.')],[2.6,3.9],10.5)
h('Shared minor functions')
para('User and account management, registration and login, contact verification, password recovery, payments, notifications and input validation were shared minor functions. Interface consistency and integration were also shared across the team.')
para('Input validation checks required details, uploaded files and appointment availability. User permissions limit access to the appropriate functions. The prototype demonstrates the service workflow; live payment and biometric-device integration remain outside the implementation.')
page('Application review')
figure(media(15),'Figure 9. NIC application verification queue',width=6.5,height=3.0)
para('The queue lists applications awaiting officer attention. Staff can search by application number or applicant name and open an application for review.',10.5)
figure(media(16),'Figure 10. Supporting documents and officer decision controls',width=6.5,height=3.65)
para('Officers inspect the submitted information and documents. They can approve an application, request specific corrections or reject it with a reason. The recorded decision is reflected in the application status.',10.5)
page('Appointment management and check-in')
figure(media(17),'Figure 11. Officer appointment schedule',width=6.1,height=3.35)
para('The schedule groups available appointments by date and time. Officers manage slot capacity so bookings can be organised around the centre workload.',10.5)
figure(media(18),'Figure 12. Appointment check-in using QR or reference number',width=6.1,height=3.25)
para('At the centre, staff find the booking using its QR code or reference number, confirm attendance and record completion of the biometric stage. The prototype records completion without capturing data from physical biometric devices.',10.5)
section_end(5)
h('Project Management',1)
h('Agile approach and sprint summary')
para('The team organised the work around a product backlog and five planned sprints [2]. Tasks were divided by major function, while shared pages and services were integrated across modules. The approach used iterative development, allowing features to be added and checked in smaller stages [9].')
table(['Sprint','Planned focus','Main outcome'],[
('1 / weeks 1-3','Accounts and administration.','Registration, login, contact verification and account management.'),
('2 / weeks 4-6','Applications and payments.','NIC/passport forms, supporting documents and simulated payment.'),
('3 / weeks 7-9','Application verification.','Officer queues, approval, rejection, correction and notifications.'),
('4 / weeks 10-12','Biometric appointments.','Slot management, booking, QR passes and check-in.'),
('5 / weeks 13-15','Tracking and supporting services.','Support, walk-ins, renewal, replacement and delivery or collection.')],[1.3,2.15,3.05],10.5)
para('The week ranges are from the original sprint plan. Development and integration overlapped as connected features became available. The milestone table on the next page summarises the development periods.')
h('Coordination and integration')
para('Each member took responsibility for a major function. Git and GitHub supported shared development and combining changes. Common page layouts, application statuses and database records helped connect the modules into one system.')
para('Integration required agreement between related functions. For example, application records had to be available to officers, appointment details had to match the citizen request, and delivery information had to remain linked to the same application. These connections were checked during development.')
page('Task distribution and timeline')
table(['Member and student ID','Major function'],[
('Weerakoon W M Y B\nIT25100565','Biometric and Appointment Management'),
('Dharshan S\nIT25100604','Citizen Support and Service Management'),
('Jeniviya G A\nIT25100689','Citizen Application Management'),
('Rithika R K\nIT25100885','Document Renewal and Delivery Management'),
('Marickar A A A\nIT25101235','Verification and Approval Management')],[1.75,4.75],10.5)
para('Each member was responsible for one major function. All minor functions were common responsibilities shared among all five team members.')
h('Development milestones')
table(['Period in 2026','Milestone'],[
('10-18 August','Set up the repository, initial pages and module structure.'),
('20 August-10 September','Develop applications, uploads, review, payment and initial support-service functions.'),
('14-27 September','Connect appointments, renewal, delivery and support; prepare the design document.'),
('5-10 October','Integrate the interface, improve validation and check connected functions.')],[1.65,4.85],10.5)
para('The source code and project setup guidance are maintained in the team repository [10]. Shared integration and document review supported preparation for the final demonstration.')
section_end(6)
h('Conclusion and Future Work',1)
h('Summary of achievements')
para('LankaID brings the main NIC and passport service tasks into one academic web application. The project provides citizen accounts, online applications, supporting-document uploads, officer review, payment records, appointments, tracking and support. Renewal, replacement and delivery or collection functions extend the service beyond a new application.')
para('The team applied requirements analysis, system modelling, database design, Java development and iterative integration. The result demonstrates how citizens and staff can use connected records and screens to manage an identity-service request.')
h('Challenges and responses')
table(['Challenge','How it was addressed'],[
('Connecting separate modules','Shared application statuses, common records and consistent navigation helped related functions work together.'),
('Keeping data consistent','The team aligned database changes and checked that records remained connected across forms and staff pages.'),
('Validating forms and bookings','Required-field checks, file validation and slot-capacity checks helped prevent incomplete or invalid requests.'),
('Managing external services','Email, SMS, payment and biometric features needed clear setup or prototype boundaries.')],[1.65,4.85],10.5)
h('Future improvements')
para('Future work should connect an authorised payment gateway and biometric devices, improve data protection, and support Sinhala and Tamil. Usability and accessibility checks with a wider group of users would help refine the screens. Further testing of security, performance and complete user journeys is needed before public deployment.')
para('Earlier agreement on shared data and regular integration would also improve future team projects by reducing changes near the submission date.')
section_end(7)
h('Individual Contribution Teamwork and Lessons Learned',1)
para('Each row summarises a member’s role, a challenge, the response and lessons learned. Shared responsibilities included integration and keeping the interface consistent.')
table(['Member','Role and contribution','Challenge and response','Lessons and reflection'],[
('Weerakoon W M Y B\nIT25100565','I worked on appointment slots, booking, QR passes and check-in. I also contributed shared styling and officer-management functions.','I needed to keep available slots and booking changes consistent. I added validation for booking conditions and checked the related citizen and officer screens.','I learned to test booking boundaries and agree shared rules early. The consistent interface helped integration; earlier database coordination would have reduced late changes.'),
('Dharshan S\nIT25100604','I worked on support tickets, complaints, walk-in appointments and CSR service pages.','I needed to connect citizen requests with staff responses. I organised the request details and status updates so the citizen and CSR could follow the same case.','I learned the importance of clear feedback and shared records. The support flow worked better after integration; earlier checks with related modules would have saved time.'),
('Jeniviya G A\nIT25100689','I worked on NIC/passport forms, drafts, uploads, corrections and application tracking.','I needed to preserve details across application steps. Validation and clear draft and submission states helped prevent incomplete requests.','I learned to check a complete application journey as well as individual forms. Shared statuses helped teamwork; agreeing upload and correction rules earlier would reduce rework.')],[1.05,1.7,2.0,1.75],10)
page('Individual reflections and teamwork')
table(['Member','Role and contribution','Challenge and response','Lessons and reflection'],[
('Rithika R K\nIT25100885','I worked on renewal and replacement requests, delivery choices and collection or receipt records.','My work depended on application details from other modules. I linked the request and delivery records to the same application and checked the information passed between screens.','I learned to agree module inputs before integration. Keeping related records together worked well; earlier checks from application through collection would improve confidence.'),
('Marickar A A A\nIT25101235','I worked on user access, contact verification, officer review and integration support.','Different users needed different pages and permissions. I used login and role checks and clear decision records to support the review process.','I learned to check both allowed and restricted actions. Recorded decisions improved clarity; earlier checks of notifications and shared functions would improve integration.')],[1.05,1.7,2.0,1.75],10)
h('Teamwork and lessons learned')
para('The team’s main achievement was connecting separately developed functions. Applications could be reviewed by staff, appointment records could be used at the centre, and related service details remained linked to the citizen request. Shared navigation made these connections easier to follow.')
para('The project showed that technical work and communication need to progress together. Agreeing data fields, status names and responsibilities early helps avoid rework. For future projects, the team should integrate smaller changes more often and allow more time to check complete user journeys.')
section_end(8)
h('References',1)
refs=[
'[1] Sri Lanka Institute of Information Technology, “SE2030 Software Engineering Group Assignment Specification,” Faculty of Computing, 2026, unpublished course document.',
'[2] Group 2026-Y2-S1-MTR-02, “Web Based Identity Issuing Service Continuous Assessment Design Document,” SLIIT, Sep. 27, 2026, unpublished project document.',
'[3] Microsoft, “SQL Server Technical Documentation,” Microsoft Learn. Accessed: Oct. 13, 2026. [Online]. Available: https://learn.microsoft.com/en-us/sql/sql-server/',
'[4] Spring, “Spring Boot Reference Documentation.” Accessed: Oct. 13, 2026. [Online]. Available: https://docs.spring.io/spring-boot/index.html',
'[5] The Thymeleaf Team, “Thymeleaf Documentation.” Accessed: Oct. 13, 2026. [Online]. Available: https://www.thymeleaf.org/documentation.html',
'[6] Tailwind Labs, “Tailwind CSS Documentation.” Accessed: Oct. 13, 2026. [Online]. Available: https://tailwindcss.com/docs',
'[7] Apache Software Foundation, “Apache Maven.” Accessed: Oct. 13, 2026. [Online]. Available: https://maven.apache.org/',
'[8] ZXing Contributors, “ZXing Barcode Scanning Library,” GitHub. Accessed: Oct. 13, 2026. [Online]. Available: https://github.com/zxing/zxing',
'[9] K. Schwaber and J. Sutherland, “The Scrum Guide,” Nov. 2020. Accessed: Oct. 13, 2026. [Online]. Available: https://scrumguides.org/scrum-guide.html',
'[10] Group 2026-Y2-S1-MTR-02, “LankaID Identity Issuing Web Service Application,” source repository. Accessed locally: Oct. 13, 2026. [Online]. Available: https://github.com/IT25101235/LankaID'
]
for s in refs:para(s,10.5)
uf=doc.settings._element.find(qn('w:updateFields'))
if uf is None:uf=OxmlElement('w:updateFields');doc.settings._element.append(uf)
uf.set(qn('w:val'),'false')
doc.core_properties.title='Web Based Identity Issuing Service Final Report';doc.core_properties.subject='SE2030 final project report group 2026-Y2-S1-MTR-02';doc.core_properties.author='Group 2026-Y2-S1-MTR-02'
doc.save(FINAL)
editable={'word/document.xml','word/styles.xml','word/settings.xml','word/_rels/document.xml.rels','[Content_Types].xml','docProps/core.xml','docProps/app.xml'}
with zipfile.ZipFile(SOURCE) as baseline,zipfile.ZipFile(FINAL) as current:
 parts={n:current.read(n) for n in current.namelist()}
 for n in baseline.namelist():
  if n not in editable:parts[n]=baseline.read(n)
with zipfile.ZipFile(FINAL,'w',zipfile.ZIP_DEFLATED) as z:
 for n,data in parts.items():z.writestr(n,data)
print('Saved',FINAL)
print('Sections',len(Document(FINAL).sections),'tables',len(Document(FINAL).tables),'figures',len(Document(FINAL).inline_shapes))
print('Source hash',hashlib.sha256(SOURCE.read_bytes()).hexdigest())
