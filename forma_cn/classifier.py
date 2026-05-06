"""Paragraph classification logic.

Inspects style name and text content to determine the role of each
paragraph — title, heading, bullet, or body.
"""

import re


def classify(paragraph):
    """Return ``'title'`` | ``'heading'`` | ``'bullet'`` | ``'body'``."""
    style = paragraph.style.name if paragraph.style else ""
    text = paragraph.text.strip()

    if not text:
        return "body"

    # ── Explicit heading styles ──
    if style == "Heading 1":
        return "title"
    if style in ("Heading 2", "Heading 3", "Heading 4"):
        return "heading"

    # ── 附件 headers ──
    if re.match(r"^附件[一二三四五]", text):
        return "title"

    # ── Section / clause headings ──
    if re.match(r"^第[一二三四五六七八九十百]+[章节条]", text):
        return "heading"
    if text in ("序言", "前言", "引言", "【引言】", "【首部及导言】"):
        return "heading"
    if re.match(r"^\d+\.\d+\s", text):
        return "heading"
    if text.startswith("第") and text.endswith("条") and len(text) < 10:
        return "heading"

    # ── Bullet / list items ──
    if re.match(r"^[·•●]", text):
        return "bullet"

    return "body"
