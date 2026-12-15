# OkeyDocu - okeydocu/reporting/pdf_document.py
# The pages of a report: upright or across, and the document that sets the text on them.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A report is set on A4, upright unless a page break turns it across; wide tables, such as
check lists side by side, get the room of the long side there. Both kinds of page keep the
same margins, so head, foot and text stand at the same distance from the edges."""

from __future__ import annotations

from dataclasses import dataclass

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate

from .logo import MARGIN_MM
from .nodes import Logo, Node, PageTurn

PORTRAIT, LANDSCAPE = "portrait", "landscape"
SIZES = {PORTRAIT: A4, LANDSCAPE: landscape(A4)}
SIDE_MARGIN = 18 * mm
FRAME_PADDING = 6


@dataclass
class Room:
    """What the page the text stands on offers: the width between the frame's paddings and
    the height between the margins."""

    orientation: str = PORTRAIT

    @property
    def usable(self) -> float:
        return SIZES[self.orientation][0] - 2 * SIDE_MARGIN - 2 * FRAME_PADDING

    @property
    def height(self) -> float:
        return SIZES[self.orientation][1] - 2 * MARGIN_MM * mm


def orientations(nodes: list[Node]) -> list[str]:
    """The orientation of the page each node is set on; a page break that stands before any
    text turns the first page."""
    current, found = PORTRAIT, []
    for node in nodes:
        if isinstance(node, PageTurn) and node.orientation in SIZES:
            current = node.orientation
        found.append(current)
    return found


def starts_turned(nodes: list[Node]) -> str:
    """The orientation of the first page: that of a page break ahead of all text."""
    for node in nodes:
        if isinstance(node, PageTurn):
            return node.orientation if node.orientation in SIZES else PORTRAIT
        if not isinstance(node, Logo):
            return PORTRAIT
    return PORTRAIT


def build(target, story: list, start: str, paint, margins: tuple[float, float],
          canvasmaker, **info) -> None:
    """Sets the story on pages of both orientations, beginning with `start`; `paint` draws
    what every page shows besides its text, `margins` are top and bottom."""
    top, bottom = margins
    templates = []
    for name in sorted(SIZES, key=lambda key: key != start):
        width, height = SIZES[name]
        frame = Frame(SIDE_MARGIN, bottom, width - 2 * SIDE_MARGIN, height - top - bottom,
                      leftPadding=FRAME_PADDING, rightPadding=FRAME_PADDING,
                      topPadding=FRAME_PADDING, bottomPadding=FRAME_PADDING, id=name)
        templates.append(PageTemplate(id=name, frames=[frame], onPage=paint,
                                      pagesize=SIZES[name], autoNextPageTemplate=name))
    document = BaseDocTemplate(target, pagesize=SIZES[start], leftMargin=SIDE_MARGIN,
                               rightMargin=SIDE_MARGIN, topMargin=top, bottomMargin=bottom,
                               pageTemplates=templates, **info)
    document.build(story, canvasmaker=canvasmaker)
