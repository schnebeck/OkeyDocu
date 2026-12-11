# OkeyDocu - okeydocu/reporting/pdf_picture.py
# A list of fields with the picture of what it describes at its right.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The picture of the tested object stands at the right of the fields that describe it, flush
with the top of the first field and the right of the printed area. The fields beside it are
narrower; those that reach below it take the full width again, so a long list flows round the
picture and can go on over the page. The names of the fields keep their column either way."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from reportlab.lib.units import mm
from reportlab.platypus import Table as PdfTable
from reportlab.platypus import TableStyle

from .pdf_parts import _photo

WIDTH = 0.43  # of the printed width: the most the picture takes
GAP = 0.03  # of the printed width, between the fields and the picture
HIGHEST = 95 * mm  # a picture taken upright is reduced to this height
ROOM = 10000  # points; more than any list of fields is high


def beside_picture(rows: list, build: Callable, path: Path, usable: float) -> list:
    """`build(rows, width)` sets the rows as a table of that width. Returns what goes into
    the report: the first rows with the picture at their right, then the rows below it; the
    plain table where the picture cannot be read."""
    image = _photo(path, usable * WIDTH)
    if image is None:
        return [build(rows, usable)]
    if image.drawHeight > HIGHEST:
        image.drawWidth *= HIGHEST / image.drawHeight
        image.drawHeight = HIGHEST
    narrow = usable * (1 - WIDTH - GAP)
    trial = build(rows, narrow)
    trial.wrap(narrow, ROOM)
    beside, reached = 0, 0.0
    for height in trial._rowHeights:
        if reached >= image.drawHeight:
            break
        reached += height
        beside += 1
    pair = PdfTable([[build(rows[:beside], narrow), image]],
                    colWidths=[usable * (1 - WIDTH), usable * WIDTH])
    pair.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    below = [build(rows[beside:], usable)] if rows[beside:] else []
    return [pair, *below]
