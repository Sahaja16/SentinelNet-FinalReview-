import os
import sys
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_cell_shading(cell, color_hex):
    shading_xml = f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>'
    cell._tc.get_or_add_tcPr().append(parse_xml(shading_xml))

def set_table_borders(table, color="CCCCCC", sz="4", val="single"):
    tblPr = table._tbl.tblPr
    borders_xml = f'''
    <w:tblBorders {nsdecls("w")}>
        <w:top w:val="single" w:sz="12" w:space="0" w:color="1A365D"/>
        <w:bottom w:val="single" w:sz="12" w:space="0" w:color="1A365D"/>
        <w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
        <w:insideV w:val="none"/>
        <w:left w:val="none"/>
        <w:right w:val="none"/>
    </w:tblBorders>
    '''
    tblPr.append(parse_xml(borders_xml))

def build_q1_paper():
    doc = Document()

    # Configure Margins
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)

    # Base Styles
    styles = doc.styles
    normal_style = styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(10)
    normal_style.font.color.rgb = RGBColor(0x1A, 0x1A, 0x1A)
    normal_style.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(3.5)

    def add_title(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(10)
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(18)
        run.bold = True
        run.font.color.rgb = RGBColor(0x0E, 0x22, 0x38)

    def add_authors():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(4)
        
        # Authors line
        run_auth = p.add_run("Rakesh Reddy Gurrala,  Mandapalli Manisha,  Thallapally Srilasya,\nVoodem sahaja,  Nitya vemulapally,  Ch akshitha\n")
        run_auth.bold = True
        run_auth.font.size = Pt(10.5)
        
        # Affiliation line
        run_aff = p.add_run("Department of Computer Science, Keshav Memorial Institute Of Technology\nHyderabad, Telangana, India\n")
        run_aff.font.size = Pt(9.5)
        run_aff.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
        
        # Emails
        run_em = p.add_run("Emails: email@example.com, mandapallimanisha@gmail.com, thallapallysrilasya@gmail.com,\nsahajareddy55@gmail.com, nityahyd24@gmail.com, akshithachalla42@gmail.com")
        run_em.font.size = Pt(8.5)
        run_em.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
        run_em.italic = True

    def add_abstract(abstract_text, keywords_list):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Inches(0.4)
        p.paragraph_format.right_indent = Inches(0.4)
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        run_lead = p.add_run("Abstract—")
        run_lead.bold = True
        run_lead.font.size = Pt(9.5)
        run_body = p.add_run(abstract_text)
        run_body.font.size = Pt(9.5)
        run_body.italic = True

        pk = doc.add_paragraph()
        pk.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pk.paragraph_format.left_indent = Inches(0.4)
        pk.paragraph_format.right_indent = Inches(0.4)
        pk.paragraph_format.space_after = Pt(14)
        run_khead = pk.add_run("Index Terms—")
        run_khead.bold = True
        run_khead.font.size = Pt(9.5)
        run_khead.italic = True
        run_kbody = pk.add_run(", ".join(keywords_list))
        run_kbody.font.size = Pt(9.5)

    def add_h1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(0x0E, 0x22, 0x38)

    def add_h2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(9)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.italic = True
        run.font.size = Pt(10.5)
        run.font.color.rgb = RGBColor(0x1A, 0x36, 0x5D)

    def add_h3(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(0x2D, 0x37, 0x48)

    def add_p(text, indent=True):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(3.5)
        if indent:
            p.paragraph_format.first_line_indent = Inches(0.2)
        run = p.add_run(text)
        run.font.size = Pt(10)
        return p

    def add_equation(math_text, eq_num):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Inches(0.4)
        p.paragraph_format.right_indent = Inches(0.4)
        p.paragraph_format.space_before = Pt(5)
        p.paragraph_format.space_after = Pt(5)
        run_math = p.add_run(math_text)
        run_math.font.name = 'Cambria Math'
        run_math.font.size = Pt(10.5)
        run_math.italic = True
        
        # Right aligned number via spacing
        run_tab = p.add_run(f"    ({eq_num})")
        run_tab.font.name = 'Times New Roman'
        run_tab.font.size = Pt(10)
        run_tab.bold = True

    def add_algorithm_box(title, lines):
        table = doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = table.cell(0, 0)
        cell.width = Inches(6.5)
        set_cell_shading(cell, "F8F9FA")
        set_cell_margins(cell, top=120, bottom=120, left=150, right=150)
        
        # Border
        tcPr = cell._tc.get_or_add_tcPr()
        borders_xml = f'''
        <w:tcBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="12" w:space="0" w:color="1A365D"/>
            <w:bottom w:val="single" w:sz="12" w:space="0" w:color="1A365D"/>
            <w:left w:val="single" w:sz="18" w:space="0" w:color="1A365D"/>
            <w:right w:val="none"/>
        </w:tcBorders>
        '''
        tcPr.append(parse_xml(borders_xml))

        p_head = cell.paragraphs[0]
        p_head.paragraph_format.space_after = Pt(6)
        r_head = p_head.add_run(title)
        r_head.bold = True
        r_head.font.size = Pt(9.5)
        r_head.font.color.rgb = RGBColor(0x0E, 0x22, 0x38)

        for l in lines:
            p_line = cell.add_paragraph()
            p_line.paragraph_format.space_after = Pt(1.5)
            p_line.paragraph_format.line_spacing = 1.05
            r_l = p_line.add_run(l)
            r_l.font.name = 'Consolas'
            r_l.font.size = Pt(8.5)
            r_l.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
            
        doc.add_paragraph().paragraph_format.space_after = Pt(4)

    def add_image_figure(img_path, caption, width_in=6.2):
        if not os.path.exists(img_path):
            print(f"WARNING: Image not found: {img_path}")
            return
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(3)
        run_img = p_img.add_run()
        run_img.add_picture(img_path, width=Inches(width_in))

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.left_indent = Inches(0.3)
        p_cap.paragraph_format.right_indent = Inches(0.3)
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(10)
        run_cap = p_cap.add_run(caption)
        run_cap.font.size = Pt(8.5)
        run_cap.italic = True
        run_cap.font.color.rgb = RGBColor(0x33, 0x33, 0x33)

    return doc, add_title, add_authors, add_abstract, add_h1, add_h2, add_h3, add_p, add_equation, add_algorithm_box, add_image_figure

print("Document builder helper module initialized.")
