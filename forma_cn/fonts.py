"""Font definitions and low-level run helpers for GB/T 9704—2012."""

from docx.shared import Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ── Font names ──
FONT_TITLE_CN = "方正小标宋简体"  # 二号 小标宋
FONT_BODY_CN = "仿宋"             # 三号 仿宋
FONT_HEAD_CN = "黑体"             # 三号 黑体（章节标题）
FONT_LATIN = "Times New Roman"

# ── Font sizes ──
SZ_TITLE = Pt(22)    # 二号
SZ_BODY = Pt(16)     # 三号
SZ_HEADING = Pt(16)  # 三号

# ── Paragraph spacing ──
LINE_SPACING = Pt(28)           # 固定值 28磅
FIRST_LINE_INDENT = Pt(32)      # 首行缩进 2字符(三号)
BULLET_LEFT = Pt(32)            # 项目符号左缩进
BULLET_HANG = Pt(-16)           # 项目符号悬挂缩进


def set_run_font(run, latin=None, cn=None, size=None, do_bold=None):
    """Set font on a *Run*, handling East-Asian font separately.

    Works at the lxml level to stay safe inside tracked-change regions.
    """
    rPr = run._r.get_or_add_rPr()

    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    if latin:
        rFonts.set(qn("w:ascii"), latin)
        rFonts.set(qn("w:hAnsi"), latin)
    if cn:
        rFonts.set(qn("w:eastAsia"), cn)

    if size is not None:
        half_pts = str(int(size.pt * 2))
        for tag in ("w:sz", "w:szCs"):
            for el in rPr.findall(qn(tag)):
                rPr.remove(el)
        sz_el = OxmlElement("w:sz")
        sz_el.set(qn("w:val"), half_pts)
        rPr.append(sz_el)
        szCs_el = OxmlElement("w:szCs")
        szCs_el.set(qn("w:val"), half_pts)
        rPr.append(szCs_el)

    if do_bold is not None:
        b_el = rPr.find(qn("w:b"))
        if b_el is None:
            b_el = OxmlElement("w:b")
            rPr.append(b_el)
        if do_bold:
            if b_el.get(qn("w:val")) == "false":
                del b_el.attrib[qn("w:val")]
        else:
            b_el.set(qn("w:val"), "false")
