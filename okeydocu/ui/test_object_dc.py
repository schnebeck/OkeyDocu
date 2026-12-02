# OkeyDocu - okeydocu/ui/test_object_dc.py
# A DC supply as it is measured: its terminal strip with plus and minus, and a PE terminal.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drawn as a power supply on its rail, as in a control cabinet: a grey housing, its output
terminals +V and -V below, the PE terminal beside. The probes come from below; the red one
goes to +V, the black one to -V, and a voltage against PE is measured from the PE terminal."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QColor, QPainter, QPen

from ..l10n import tr
from .test_object_parts import CENTER, INK, LINE, Anchor, bold_font, screw

HOUSING, RAIL, LABEL = QColor("#c9ced3"), QColor("#9aa1a8"), QColor("#2b6cb0")


def dc_supply(painter: QPainter, box: QRectF, lines: list[str], poles: int = 2,
              n_left: bool = False, live: bool = True) -> dict[str, Anchor]:
    painter.save()
    unit = QRectF(box.left() + box.width() * 0.22, box.top() + 40, 190, 150)
    painter.setPen(QPen(LINE, 1.5))
    painter.setBrush(RAIL)
    painter.drawRect(QRectF(unit.left() - 40, unit.center().y() - 9, unit.width() + 80, 18))
    painter.setBrush(HOUSING)
    painter.drawRoundedRect(unit, 6, 6)
    painter.setBrush(LABEL)
    painter.drawRect(QRectF(unit.left() + 14, unit.top() + 14, unit.width() - 28, 34))
    painter.setPen(QColor("#ffffff"))
    painter.setFont(bold_font(painter))
    painter.drawText(QRectF(unit.left() + 14, unit.top() + 14, unit.width() - 28, 34), CENTER,
                     "DC \u2393")
    painter.setPen(INK)
    painter.drawText(QRectF(unit.left(), unit.top() + 56, unit.width(), 18), CENTER,
                     tr("Power supply"))
    terminals = {}
    for index, (key, label) in enumerate((("plus", "+V"), ("minus", "\u2212V"), ("pe", "PE"))):
        centre = QPointF(unit.left() + 40 + index * 55, unit.bottom() - 26)
        screw(painter, centre, label, False)
        terminals[key] = Anchor(QPointF(centre.x(), centre.y() + 7), 1)
    painter.restore()
    return terminals
