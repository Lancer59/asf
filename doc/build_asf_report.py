from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

OUT = Path('ASF_Project_Report_First_Draft.docx')
SRC = Path('ASF_REPORT_CONTENT.md')
doc = Document()
sec = doc.sections[0]
sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Inches(1)
sec.page_width = Inches(8.27); sec.page_height = Inches(11.69)
sec.header_distance = sec.footer_distance = Inches(.5)

def font(style, size, bold=None):
    style.font.name='Times New Roman'; style.font.size=Pt(size); style.font.color.rgb=RGBColor(0,0,0)
    if bold is not None: style.font.bold=bold
    rp=style._element.get_or_add_rPr(); rf=rp.rFonts
    if rf is None: rf=OxmlElement('w:rFonts'); rp.insert(0,rf)
    for k in ('ascii','hAnsi','eastAsia'): rf.set(qn('w:'+k),'Times New Roman')

normal=doc.styles['Normal']; font(normal,12); normal.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
normal.paragraph_format.line_spacing=1.5; normal.paragraph_format.space_after=Pt(6); normal.paragraph_format.first_line_indent=Inches(.3)
for name,size,align in [('Title',16,WD_ALIGN_PARAGRAPH.CENTER),('Heading 1',16,WD_ALIGN_PARAGRAPH.CENTER),('Heading 2',14,WD_ALIGN_PARAGRAPH.LEFT),('Heading 3',14,WD_ALIGN_PARAGRAPH.LEFT)]:
    s=doc.styles[name]; font(s,size,True); s.paragraph_format.alignment=align; s.paragraph_format.keep_with_next=True
    s.paragraph_format.space_before=Pt(12); s.paragraph_format.space_after=Pt(6); s.paragraph_format.line_spacing=1.5; s.paragraph_format.first_line_indent=Inches(0)

foot=sec.footer.paragraphs[0]; foot.alignment=WD_ALIGN_PARAGRAPH.CENTER
run=foot.add_run('AGENT SKILL FOUNDRY  |  '); run.font.name='Times New Roman'; run.font.size=Pt(10)
fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); foot._p.append(fld)

def shade(cell,color):
    sh=OxmlElement('w:shd'); sh.set(qn('w:fill'),color); cell._tc.get_or_add_tcPr().append(sh)
def add_table(rows):
    t=doc.add_table(rows=0,cols=len(rows[0])); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.style='Table Grid'
    borders=OxmlElement('w:tblBorders')
    for edge in ('top','left','bottom','right','insideH','insideV'):
        el=OxmlElement('w:'+edge); el.set(qn('w:val'),'single'); el.set(qn('w:sz'),'4'); el.set(qn('w:color'),'D9D9D9'); borders.append(el)
    t._tbl.tblPr.append(borders)
    margins=OxmlElement('w:tblCellMar')
    for side,val in [('top','90'),('left','110'),('bottom','90'),('right','110')]:
        el=OxmlElement('w:'+side); el.set(qn('w:w'),val); el.set(qn('w:type'),'dxa'); margins.append(el)
    t._tbl.tblPr.append(margins)
    for ri,row in enumerate(rows):
        cells=t.add_row().cells
        for j,val in enumerate(row):
            cells[j].text=val; cells[j].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if ri==0: shade(cells[j],'D9E2F3')
            elif ri%2==0: shade(cells[j],'F5F7FA')
            for p in cells[j].paragraphs:
                p.paragraph_format.first_line_indent=Inches(0); p.paragraph_format.line_spacing=1.5; p.paragraph_format.space_after=Pt(3)
                for r in p.runs: r.font.name='Times New Roman'; r.font.size=Pt(12); r.bold=(ri==0)
        if ri==0:
            pr=t.rows[0]._tr.get_or_add_trPr(); rep=OxmlElement('w:tblHeader'); rep.set(qn('w:val'),'true'); pr.append(rep)
    doc.add_paragraph().paragraph_format.space_after=Pt(2)

def add_text(text):
    current_prefix='1'; table_counts={}; current_section='Project table'
    for raw in text.splitlines():
        line=raw.strip()
        if not line: continue
        if line == '# CONTENTS':
            doc.add_heading('CONTENTS',1)
            p=doc.add_paragraph(); p.paragraph_format.first_line_indent=Inches(0)
            r=p.add_run(); begin=OxmlElement('w:fldChar'); begin.set(qn('w:fldCharType'),'begin'); r._r.append(begin)
            r=p.add_run(); instr=OxmlElement('w:instrText'); instr.set(qn('xml:space'),'preserve'); instr.text=' TOC \\o "1-3" \\h \\z \\u '; r._r.append(instr)
            r=p.add_run(); sep=OxmlElement('w:fldChar'); sep.set(qn('w:fldCharType'),'separate'); r._r.append(sep)
            t=OxmlElement('w:t'); t.text='Update this table in Word to populate headings and page numbers.'; r._r.append(t)
            r=p.add_run(); end=OxmlElement('w:fldChar'); end.set(qn('w:fldCharType'),'end'); r._r.append(end)
        elif line.startswith('Update the Word table of contents'): continue
        elif line.startswith('# '):
            title=line[2:]; doc.add_heading(title,1)
            import re
            m=re.match(r'CHAPTER\s+(\d+)',title)
            a=re.match(r'APPENDIX\s+([A-N])',title)
            if m: current_prefix=m.group(1)
            elif a: current_prefix=a.group(1)
            if m or a: table_counts[current_prefix]=0
        elif line.startswith('## '):
            current_section=line[3:]; doc.add_heading(current_section,2)
        elif line.startswith('### '): doc.add_heading(line[4:],3)
        elif line.startswith('TABLE|'):
            rows=[r.split('|') for r in line[6:].split('||')]
            rows=[r[:-1] if r and r[-1]=='' else r for r in rows]
            rows=[[cell.replace('#TODO','Pending') for cell in row] for row in rows]
            table_counts[current_prefix]=table_counts.get(current_prefix,0)+1
            cp=current_prefix
            label=f'Table {cp}.{table_counts[cp]}' if cp.isdigit() else f'Table {cp}.{table_counts[cp]}'
            cap=doc.add_paragraph(); cap.alignment=WD_ALIGN_PARAGRAPH.CENTER; cap.paragraph_format.first_line_indent=Inches(0); cap.paragraph_format.keep_with_next=True
            rr=cap.add_run(f'{label} {current_section}'); rr.bold=True; rr.font.name='Times New Roman'; rr.font.size=Pt(11)
            add_table(rows)
        elif line.startswith('PAGEBREAK'):
            doc.add_page_break()
        elif line.startswith('> '):
            p=doc.add_paragraph(); p.paragraph_format.first_line_indent=Inches(0); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            rr=p.add_run(line[2:]); rr.bold=True; rr.font.name='Times New Roman'; rr.font.size=Pt(11)
        else:
            p=doc.add_paragraph(); p.add_run(line)

def title_page():
    for _ in range(2): doc.add_paragraph()
    for txt,bold in [('KARNATAKA STATE OPEN UNIVERSITY',True),('Manasagangothri, Mysuru - 570006',False),('DEPARTMENT OF STUDIES IN COMPUTER SCIENCE',True),('',False),('A MAJOR PROJECT REPORT',True),('ON',False),('AGENT SKILL FOUNDRY: A DYNAMIC SKILL LIFECYCLE MANAGEMENT FRAMEWORK FOR AGENTIC AI SYSTEMS',True),('Submitted in partial fulfilment of the requirements for the award of the degree of',False),('MASTER OF SCIENCE IN COMPUTER SCIENCE',True),('Submitted by',False),('SANATH GOUTHAM | Register No. 08P241272300047',True),('M.Sc. Computer Science - Fourth Semester',False),('Under the guidance of',False),('DR. NAVEEN KUMAR C. G. | Associate Professor',True),('Department of Studies in Computer Science, Karnataka State Open University',False),('DECEMBER 2026',True)]:
        p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.first_line_indent=Inches(0); p.paragraph_format.line_spacing=1.5
        if txt=='DECEMBER 2026': txt='NOVEMBER 2026'
        r=p.add_run(txt); r.font.name='Times New Roman'; r.font.size=Pt(16 if txt.startswith('AGENT SKILL FOUNDRY:') else (14 if bold else 12)); r.bold=bold
    doc.add_page_break()

title_page()
doc.core_properties.title='Agent Skill Foundry Project Report First Draft'
doc.core_properties.author='Sanath Goutham'
content=SRC.read_text(encoding='utf-8')
add_text(content)
settings=doc.settings._element; upd=OxmlElement('w:updateFields'); upd.set(qn('w:val'),'true'); settings.append(upd)
doc.save(OUT)
print(OUT.resolve(), 'paragraphs=',len(doc.paragraphs),'tables=',len(doc.tables))
