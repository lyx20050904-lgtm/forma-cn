"""Core formatting engine.

Orchestrates page setup, paragraph formatting, and per-run font
changes across a whole document.
"""

import os
import re

from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.text.run import Run

from .classifier import classify
from .fonts import (
    set_run_font,
    FONT_TITLE_CN,
    FONT_BODY_CN,
    FONT_HEAD_CN,
    FONT_LATIN,
    SZ_TITLE,
    SZ_BODY,
    SZ_HEADING,
    LINE_SPACING,
    FIRST_LINE_INDENT,
    BULLET_LEFT,
    BULLET_HANG,
)

# XML namespace for OOXML word-processing
NS_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def _get_all_run_elements(paragraph):
    """Return all ``<w:r>`` elements, including those inside ``<w:ins>``."""
    return paragraph._p.findall(".//w:r", {"w": NS_W})


class FormatEngine:
    """Apply GB/T 9704—2012 formatting to a single document."""

    # ── class-level overrides (handy for subclasses or API users) ──
    MARGIN_TOP = Cm(3.7)
    MARGIN_BOTTOM = Cm(3.5)
    MARGIN_LEFT = Cm(2.8)
    MARGIN_RIGHT = Cm(2.6)
    PAGE_WIDTH = Cm(21.0)
    PAGE_HEIGHT = Cm(29.7)

    def __init__(self, filepath):
        self.filepath = filepath
        self.doc = Document(filepath)

    # ── Public API ──

    def run(self):
        """Apply all formatting and return the modified *Document*."""
        self._set_page_layout()
        for paragraph in self.doc.paragraphs:
            self._format_paragraph(paragraph)
        return self.doc

    def save(self, output_path=None, suffix="_格式化"):
        """Persist the formatted document.

        If *output_path* is ``None`` the output filename is derived by
        inserting *suffix* before the extension.
        """
        if output_path is None:
            d = os.path.dirname(self.filepath)
            base, ext = os.path.splitext(os.path.basename(self.filepath))
            output_path = os.path.join(d, f"{base}{suffix}{ext}")
        self.doc.save(output_path)
        return output_path

    # ── Page layout ──

    def _set_page_layout(self):
        for sec in self.doc.sections:
            sec.top_margin = self.MARGIN_TOP
            sec.bottom_margin = self.MARGIN_BOTTOM
            sec.left_margin = self.MARGIN_LEFT
            sec.right_margin = self.MARGIN_RIGHT
            sec.page_width = self.PAGE_WIDTH
            sec.page_height = self.PAGE_HEIGHT

    # ── Paragraph-level formatting ──

    def _format_paragraph(self, paragraph):
        kind = classify(paragraph)

        # Paragraph-format properties
        pf = paragraph.paragraph_format
        pf.line_spacing = LINE_SPACING
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)

        if kind == "title":
            pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.first_line_indent = None
            pf.space_before = Pt(12)
            pf.space_after = Pt(12)
        elif kind == "heading":
            pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf.first_line_indent = None
            pf.space_before = Pt(6)
            pf.space_after = Pt(3)
        elif kind == "bullet":
            pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pf.first_line_indent = BULLET_HANG
            pf.left_indent = BULLET_LEFT
        else:  # body
            pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pf.first_line_indent = FIRST_LINE_INDENT

        # Run-level font
        for r_elem in _get_all_run_elements(paragraph):
            run = Run(r_elem, paragraph)
            self._apply_run_font(run, kind)

    def _apply_run_font(self, run, kind):
        if kind == "title":
            set_run_font(run, latin=FONT_LATIN, cn=FONT_TITLE_CN, size=SZ_TITLE)
        elif kind == "heading":
            set_run_font(run, latin=FONT_LATIN, cn=FONT_HEAD_CN, size=SZ_HEADING, do_bold=True)
        else:
            set_run_font(run, latin=FONT_LATIN, cn=FONT_BODY_CN, size=SZ_BODY)
