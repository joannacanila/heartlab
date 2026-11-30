"""
Build paper/research_paper.docx (editable, native Word equations) and research_paper.pdf
from paper/research_paper.md.

    cd paper && python3 build_paper.py

Requires pandoc (>= 3.1), python-docx and LibreOffice (soffice) for the PDF.
Layout: US Letter, 1-inch margins, single column, ACM-style serif typography,
numbered sections, "Figure n." / "Table n." captions (tables captioned above, figures below),
three-rule tables, page numbers in the footer.
"""
from __future__ import annotations

import copy
import re
import subprocess
from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Inches, RGBColor

HERE = Path(__file__).resolve().parent
MD = HERE / "research_paper.md"
REF = HERE / "build" / "reference.docx"
RAW = HERE / "build" / "pandoc_output.docx"
OUT = HERE / "research_paper.docx"

SERIF = "Times New Roman"      # rendered with the metric-compatible Liberation Serif where TNR is absent
MONO = "Courier New"
INK = RGBColor(0x1F, 0x23, 0x28)
SHORT_TITLE = "HEARTLAB: Empirical Model of CHD Mortality and Risk Factors"


# --------------------------------------------------------------------------- reference document
def set_font(style, name, size=None, bold=None, italic=None, color=None):
    f = style.font
    f.name = name
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts"); rpr.append(rfonts)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(a), name)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rfonts.get(qn(a)) is not None:
            del rfonts.attrib[qn(a)]
    if size: f.size = Pt(size)
    if bold is not None: f.bold = bold
    if italic is not None: f.italic = italic
    f.color.rgb = color or INK


def para(style, before=0, after=0, line=None, align=None, keep_next=None, first_indent=None):
    pf = style.paragraph_format
    pf.space_before, pf.space_after = Pt(before), Pt(after)
    if line: pf.line_spacing = line
    if align is not None: pf.alignment = align
    if keep_next is not None: pf.keep_with_next = keep_next
    if first_indent is not None: pf.first_line_indent = first_indent


def make_reference():
    REF.parent.mkdir(exist_ok=True)
    data = subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"], capture_output=True, check=True).stdout
    REF.write_bytes(data)
    d = docx.Document(REF)
    _st = d.styles
    class _S:
        def __getitem__(self, k):
            for x in _st:
                if x.name and x.name.lower() == k.lower():
                    return x
            raise KeyError(k)
        def __iter__(self):
            return iter(_st)
    st = _S()
    sec = d.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Inches(1))
    for name in ("Normal", "Body Text", "First Paragraph", "Compact", "Block Text"):
        set_font(st[name], SERIF, 11)
    para(st["Body Text"], 0, 6, 1.15, WD_ALIGN_PARAGRAPH.JUSTIFY)
    para(st["First Paragraph"], 0, 6, 1.15, WD_ALIGN_PARAGRAPH.JUSTIFY)
    para(st["Compact"], 0, 2, 1.1)
    set_font(st["Title"], SERIF, 17, bold=True); para(st["Title"], 0, 10, 1.05, WD_ALIGN_PARAGRAPH.CENTER)
    for i, (size, before, after) in enumerate(((13, 16, 6), (11.5, 12, 4), (11, 10, 3)), start=1):
        h = st[f"Heading {i}"]
        set_font(h, SERIF, size, bold=True, italic=False)
        para(h, before, after, 1.1, WD_ALIGN_PARAGRAPH.LEFT, keep_next=True)
    for name in ("Caption", "Image Caption", "Table Caption"):
        set_font(st[name], SERIF, 9.5, italic=False)
        para(st[name], 4, 10, 1.1, WD_ALIGN_PARAGRAPH.JUSTIFY)
    para(st["Table Caption"], 10, 4, 1.1, WD_ALIGN_PARAGRAPH.JUSTIFY, keep_next=True)
    para(st["Captioned Figure"], 10, 0, 1.0, WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)
    para(st["Figure"], 10, 0, 1.0, WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)
    if "Source Code" in [x.name for x in st]:
        set_font(st["Source Code"], MONO, 8.5)
    d.save(REF)


# --------------------------------------------------------------------------- post-processing helpers
def border(el_pr, edges, sz=8, color="1F2328"):
    b = el_pr.find(qn("w:tblBorders")) if el_pr.tag == qn("w:tblPr") else el_pr.find(qn("w:tcBorders"))
    if b is None:
        b = OxmlElement("w:tblBorders" if el_pr.tag == qn("w:tblPr") else "w:tcBorders")
        el_pr.append(b)
    for e in edges:
        x = b.find(qn(f"w:{e}"))
        if x is None:
            x = OxmlElement(f"w:{e}"); b.append(x)
        x.set(qn("w:val"), "single"); x.set(qn("w:sz"), str(sz)); x.set(qn("w:color"), color); x.set(qn("w:space"), "0")


def no_borders(tbl_pr):
    b = tbl_pr.find(qn("w:tblBorders"))
    if b is not None:
        tbl_pr.remove(b)
    b = OxmlElement("w:tblBorders")
    for e in ("top", "left", "bottom", "right", "insideH", "insideV"):
        x = OxmlElement(f"w:{e}"); x.set(qn("w:val"), "nil"); b.append(x)
    tbl_pr.append(b)


def set_widths(t, total_in=6.5):
    """Column widths proportional to content length (clamped), so short numeric columns stay narrow."""
    ncol = len(t.columns)
    weights = []
    for c in range(ncol):
        lens = []
        for row in t.rows:
            txt = row.cells[c].text.strip()
            longest_word = max((len(w) for w in txt.split()), default=1)
            lens.append(max(min(len(txt), 34), longest_word))
        weights.append(max(max(lens), 9))
    tw = sum(weights)
    widths = [int(total_in * 1440 * w / tw) for w in weights]
    grid = t._tbl.tblGrid
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(w))
    for row in t.rows:
        for c, cell in enumerate(row.cells):
            tc_pr = cell._tc.get_or_add_tcPr()
            tcw = tc_pr.find(qn("w:tcW"))
            if tcw is None:
                tcw = OxmlElement("w:tcW"); tc_pr.append(tcw)
            tcw.set(qn("w:w"), str(widths[c])); tcw.set(qn("w:type"), "dxa")
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); t._tbl.tblPr.append(lay)


def style_table(t):
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_widths(t)
    tbl_pr = t._tbl.tblPr
    st = tbl_pr.find(qn("w:tblStyle"))
    if st is not None:
        tbl_pr.remove(st)
    no_borders(tbl_pr)
    border(tbl_pr, ("top", "bottom"), sz=10)
    w = tbl_pr.find(qn("w:tblW"))
    if w is not None:
        w.set(qn("w:type"), "dxa"); w.set(qn("w:w"), str(int(6.5 * 1440)))
    for r_i, row in enumerate(t.rows):
        tr_pr = row._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit"); tr_pr.append(cant)
        if r_i == 0:
            hdr = OxmlElement("w:tblHeader"); tr_pr.append(hdr)
        for cell in row.cells:
            tc_pr = cell._tc.get_or_add_tcPr()
            mar = OxmlElement("w:tcMar")
            for side, v in (("top", 30), ("left", 70), ("bottom", 30), ("right", 70)):
                m = OxmlElement(f"w:{side}"); m.set(qn("w:w"), str(v)); m.set(qn("w:type"), "dxa"); mar.append(m)
            tc_pr.append(mar)
            if r_i == 0:
                border(tc_pr, ("bottom",), sz=6)
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.05
                p.paragraph_format.keep_with_next = (r_i < len(t.rows) - 1) and len(t.rows) <= 9
                for r in p.runs:
                    r.font.size = Pt(9)
                    r.font.name = SERIF
                    if r_i == 0:
                        r.font.bold = True


def prefix_caption(p, label):
    first = p.runs[0] if p.runs else None
    r = p.add_run(label + "  ")
    r.font.bold = True
    r.font.size = Pt(9.5)
    r._r.getparent().remove(r._r)
    if first is not None:
        first._r.addprevious(r._r)
    else:
        p._p.append(r._r)


def add_page_number_footer(section):
    f = section.footer.paragraphs[0]
    f.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = f.add_run()
    for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
        if kind:
            fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), kind); run._r.append(fc)
        else:
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = text; run._r.append(it)
    run.font.size = Pt(9); run.font.name = SERIF
    h = section.header.paragraphs[0]
    h.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = h.add_run(SHORT_TITLE); hr.font.size = Pt(8.5); hr.font.name = SERIF; hr.font.italic = True
    hr.font.color.rgb = RGBColor(0x6E, 0x76, 0x81)
    section.different_first_page_header_footer = True
    fp = section.first_page_footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = copy.deepcopy(run._r); fp._p.append(r2)


def shade(p, fill="F3F5F7"):
    ppr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
    ppr.append(shd)


def number_equation(p, omp):
    pf = p.paragraph_format
    pf.space_before = Pt(5); pf.space_after = Pt(7); pf.first_line_indent = Inches(0)
    num = None
    for t in omp.iter(qn("m:t")):
        m = re.fullmatch(r"EQNUM(\d+)", t.text or "")
        if m:
            num = m.group(1)
            r = t.getparent(); r.getparent().remove(r)
            break
    if num is None:
        pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        return
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.tab_stops.add_tab_stop(Inches(3.25), alignment=1)   # centre
    pf.tab_stops.add_tab_stop(Inches(6.5), alignment=2)    # right
    omath = omp.find(qn("m:oMath"))
    omp.addprevious(omath)
    omp.getparent().remove(omp)
    def run(text=None, tab=False):
        r = OxmlElement("w:r")
        if tab:
            r.append(OxmlElement("w:tab"))
        if text:
            t = OxmlElement("w:t"); t.text = text; r.append(t)
        return r
    omath.addprevious(run(tab=True))
    after = run(tab=True); omath.addnext(after)
    after.addnext(run(f"({num})"))


ORDER = {
    "pPr": "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs "
           "suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd "
           "snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc textDirection textAlignment "
           "textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange",
    "tblPr": "tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing tblInd "
             "tblBorders shd tblLayout tblCellMar tblLook tblCaption tblDescription",
    "tcPr": "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark",
}


def reorder(root):
    """Put property children in the order the WordprocessingML schema requires."""
    for tag, seq in ORDER.items():
        rank = {qn(f"w:{n}"): i for i, n in enumerate(seq.split())}
        for el in root.iter(qn(f"w:{tag}")):
            kids = list(el)
            kids.sort(key=lambda k: rank.get(k.tag, 999))
            for k in kids:
                el.remove(k)
            for k in kids:
                el.append(k)


# --------------------------------------------------------------------------- build
def build():
    make_reference()
    subprocess.run(["pandoc", str(MD), "-o", str(RAW), "--reference-doc", str(REF), "--number-sections",
                    "--resource-path", str(HERE), "--highlight-style", "monochrome",
                    "-f", "markdown+tex_math_dollars+pipe_tables+implicit_figures"], check=True)
    d = docx.Document(RAW)
    body = d.element.body

    fig_n = tab_n = 0
    in_refs = False
    in_abstract = False
    for p in d.paragraphs:
        sname = p.style.name
        text = p.text.strip()
        if sname.startswith("Heading"):
            in_refs = text.startswith("References")
            in_abstract = text.startswith("Abstract")
            if text.startswith("Appendix"):
                p.paragraph_format.page_break_before = False
            continue
        if sname == "Image Caption":
            fig_n += 1
            prefix_caption(p, f"Figure {fig_n}.")
        elif sname == "Table Caption":
            tab_n += 1
            prefix_caption(p, f"Table {tab_n}.")
        elif sname == "Source Code":
            p.paragraph_format.left_indent = Inches(0.15)
            p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.line_spacing = 1.0
            shade(p)
            for r in p.runs:
                r.font.size = Pt(8.5); r.font.name = MONO
        elif in_refs and re.match(r"^\[\d+\]", text):
            pf = p.paragraph_format
            pf.left_indent = Inches(0.35); pf.first_line_indent = Inches(-0.35)
            pf.space_after = Pt(3); pf.line_spacing = 1.05
            pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for r in p.runs:
                r.font.size = Pt(9.5)
        elif in_abstract and sname in ("First Paragraph", "Body Text"):
            for r in p.runs:
                r.font.size = Pt(10.5)
        # display equations: centred, with the number right-aligned on the same line
        omp = p._p.find(".//" + qn("m:oMathPara"))
        if omp is not None:
            number_equation(p, omp)

    # author block: the two paragraphs right after the title
    paras = d.paragraphs
    for i, p in enumerate(paras):
        if p.style.name == "Title":
            for q in paras[i + 1:i + 3]:
                q.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
                q.paragraph_format.space_after = Pt(2)
            paras[i + 2].paragraph_format.space_after = Pt(14)
            break

    for t in d.tables:
        style_table(t)
        nxt = t._tbl.getnext()
        if nxt is not None and nxt.tag == qn("w:p"):
            ppr = nxt.get_or_add_pPr()
            sp = ppr.find(qn("w:spacing"))
            if sp is None:
                sp = OxmlElement("w:spacing"); ppr.append(sp)
            sp.set(qn("w:before"), "200")

    # figures: keep image with caption, cap width at text width
    for shape in d.inline_shapes:
        max_w = Inches(6.5)
        if shape.width > max_w:
            ratio = max_w / shape.width
            shape.width = int(shape.width * ratio); shape.height = int(shape.height * ratio)

    for s in d.sections:
        add_page_number_footer(s)

    reorder(d.element.body)
    for s in d.sections:
        for part in (s.header, s.footer, s.first_page_footer):
            reorder(part._element)
    props = d.core_properties
    props.title = "HEARTLAB: An Empirical Regression Model of State-Level CHD Mortality"
    props.subject = "Computational Science Final Project"
    props.author = "[Group members]"
    d.save(OUT)
    subprocess.run(["zip", "-q", "-d", str(OUT), "*/"], capture_output=True)
    print(f"{OUT.name}: {fig_n} figures, {tab_n} tables")


def pdf():
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(HERE), str(OUT)],
                   check=True, capture_output=True, timeout=180)
    print("research_paper.pdf written")


if __name__ == "__main__":
    build()
    pdf()
