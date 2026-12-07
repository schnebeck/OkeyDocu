# OkeyDocu - okeydocu/ui/primary.py
# The one colour of the workspace: the row measuring starts from, and the button that leads.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Colour is spent in one place. The row measuring starts from lies on a tint of the
highlight colour of the desktop, and the step to take next in it is a button in that colour
itself. Both are mixed from the palette, so they follow a light and a dark theme alike."""

from __future__ import annotations

from PySide6.QtGui import QColor, QFont, QPalette
from PySide6.QtWidgets import QPushButton, QWidget

from .board import row_height

SHARE = 0.14  # of the highlight colour in the tint
INSET = 1  # the face of a button of the style lies this far inside its widget
STYLE = """
QPushButton {{ background: {face}; color: {ink}; border: 1px solid {face};
               border-radius: 3px; padding: 0 14px; margin: {inset}px; }}
QPushButton:hover {{ background: {hover}; border-color: {hover}; }}
QPushButton:pressed {{ background: {pressed}; border-color: {pressed}; }}
QPushButton:disabled {{ background: transparent; color: {faint}; border-color: {faint}; }}
"""


def mixed(ground: QColor, colour: QColor, share: float) -> QColor:
    """`ground` with `share` of `colour` in it."""
    return QColor(*(round(g + (c - g) * share) for g, c in
                    zip(ground.getRgb()[:3], colour.getRgb()[:3])))


def tint(widget: QWidget) -> None:
    """Fills the widget with the tint; what stands in it keeps its own face."""
    palette = widget.palette()
    ground = palette.color(QPalette.ColorRole.Window)
    palette.setColor(QPalette.ColorRole.Window,
                     mixed(ground, palette.color(QPalette.ColorRole.Highlight), SHARE))
    widget.setPalette(palette)
    widget.setAutoFillBackground(True)


def primary(button: QPushButton) -> QPushButton:
    """The button that leads on: in the highlight colour, its words a little heavier."""
    palette = button.palette()
    face = palette.color(QPalette.ColorRole.Highlight)
    ground = palette.color(QPalette.ColorRole.Window)
    font = button.font()
    font.setWeight(QFont.Weight.DemiBold)
    button.setFont(font)
    button.setStyleSheet(STYLE.format(
        inset=INSET, face=face.name(), ink=palette.color(QPalette.ColorRole.HighlightedText).name(),
        hover=face.lighter(112).name(), pressed=face.darker(112).name(),
        faint=mixed(ground, palette.color(QPalette.ColorRole.WindowText), 0.35).name()))
    button.setFixedHeight(row_height())
    return button
