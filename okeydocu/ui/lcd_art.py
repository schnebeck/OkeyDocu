# OkeyDocu - okeydocu/ui/lcd_art.py
# Paints the segment display of a hand-held meter: digits, units, symbols and bar graph.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Laid out like the display of the BM877: symbols along the top, the secondary reading at the
top right, the primary reading large below it with its unit beside, the bar graph at the foot.
Every digit is drawn from seven slanted segments; unlit segments and symbols stay faintly
visible, as on the glass of a real display."""

from __future__ import annotations

import re

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPolygonF

from ..devices import lcd as marks
from ..devices.lcd import Lcd

ON, GHOST = QColor("#18201b"), QColor(24, 32, 27, 26)
SLANT = 0.12  # of the height, how far a digit leans to the right
# Segments a to g of each character; a top, b upper right, c lower right, d bottom, e lower
# left, f upper left, g middle.
SEGMENTS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd",
            "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g", " ": "",
            "O": "abcdef", "L": "fed", "E": "afged", "r": "eg", "P": "abefg", "n": "ceg",
            "A": "abcefg", "F": "aefg", "S": "afgcd", "H": "bcefg", "o": "cdeg", "I": "bc",
            "t": "defg", "U": "bcdef", "C": "adef"}


def _segment(name: str, box: QRectF) -> QPolygonF:
    """One segment of a digit in `box`, leaning right as the display's digits do."""
    w, h, t = box.width(), box.height(), box.width() * 0.16
    half = h / 2
    ends = {"a": ((t, 0), (w - t, 0), (w - 1.6 * t, t), (1.6 * t, t)),
            "d": ((1.6 * t, h - t), (w - 1.6 * t, h - t), (w - t, h), (t, h)),
            "g": ((t, half), (1.6 * t, half - t / 2), (w - 1.6 * t, half - t / 2),
                  (w - t, half), (w - 1.6 * t, half + t / 2), (1.6 * t, half + t / 2)),
            "f": ((0, t), (t, 1.6 * t), (t, half - t), (0, half - t / 2)),
            "e": ((0, half + t / 2), (t, half + t), (t, h - 1.6 * t), (0, h - t)),
            "b": ((w, t), (w, half - t / 2), (w - t, half - t), (w - t, 1.6 * t)),
            "c": ((w, half + t / 2), (w, h - t), (w - t, h - 1.6 * t), (w - t, half + t))}
    lean = h * SLANT
    return QPolygonF([QPointF(box.left() + x + lean * (1 - y / h), box.top() + y)
                      for x, y in ends[name]])


def _digits(painter: QPainter, box: QRectF, text: str, count: int) -> None:
    """`text` right-aligned in `count` places; a point belongs to the digit before it."""
    places: list[tuple[str, bool]] = []
    for char in text:
        if char in ".," and places:
            places[-1] = (places[-1][0], True)
        else:
            places.append((char, False))
    places = [(" ", False)] * (count - len(places)) + places[-count:]
    pitch = box.width() / count
    for index, (char, point) in enumerate(places):
        cell = QRectF(box.left() + index * pitch + pitch * 0.08, box.top(), pitch * 0.72,
                      box.height())
        lit = SEGMENTS.get(char, "")
        for name in "abcdefg":
            painter.setBrush(ON if name in lit else GHOST)
            painter.drawPolygon(_segment(name, cell))
        painter.setBrush(ON if point else GHOST)
        size = pitch * 0.12
        painter.drawEllipse(QRectF(cell.right() + pitch * 0.04, cell.bottom() - size,
                                   size, size))


def _word(painter: QPainter, x: float, y: float, words: str, size: float, lit: bool,
          boxed: bool = False) -> float:
    font = QFont("DejaVu Sans")
    font.setPixelSize(max(int(size), 6))
    font.setBold(True)
    painter.setFont(font)
    width = painter.fontMetrics().horizontalAdvance(words)
    color = ON if lit else GHOST
    if boxed:
        painter.setBrush(color)
        painter.drawRect(QRectF(x - 2, y - size * 0.95, width + 4, size * 1.15))
        painter.setPen(QColor("#c9d2c6") if lit else GHOST)
    else:
        painter.setPen(color)
    painter.drawText(QPointF(x, y), words)
    painter.setPen(Qt.PenStyle.NoPen)
    return width


def _figure(raw: str) -> tuple[str, str]:
    """Digits and unit of a figure as stored and as the meter showed it, such as ">550M\u03a9":
    the sign of a range exceeded is dropped, the display has none of its own."""
    found = re.match(r"\s*[<>]?\s*([-+]?[0-9.,]+)\s*(.*)", raw)
    return (found.group(1).replace(",", "."), found.group(2).strip()) if found else (raw, "")


def paint_lcd(painter: QPainter, box: QRectF, view: Lcd, values: dict[str, str]) -> None:
    painter.save()
    painter.setPen(Qt.PenStyle.NoPen)
    w, h = box.width(), box.height()
    x0, y0 = box.left(), box.top()
    primary, primary_unit, beyond = view.primary, view.primary_unit, False
    if view.reading and view.reading in values:
        primary, primary_unit = _figure(values[view.reading])  # a ratio stands without unit
        beyond = values[view.reading].lstrip().startswith(">")
    secondary = view.secondary
    if view.secondary_reading and view.secondary_reading in values:
        secondary = _figure(values[view.secondary_reading])[0]
    lit = set(view.marks)
    size = h * 0.065
    x = x0 + w * 0.03
    for mark, words, boxed in ((marks.AUTO, "AUTO", True), (marks.DAR, "DAR", True),
                               (marks.HOLD, "H", True), (marks.REC, "R", True),
                               (marks.COMPARE, "C", True), (marks.PI, "PI", True)):
        x += _word(painter, x, y0 + h * 0.10, words, size, mark in lit, boxed) + w * 0.018
    _word(painter, x0 + w * 0.03, y0 + h * 0.19, "MAX MIN", size * 0.9,
          marks.MAX in lit or marks.MIN in lit)
    _battery(painter, QRectF(x0 + w * 0.03, y0 + h * 0.235, w * 0.045, h * 0.04),
             marks.BATTERY in lit)
    _word(painter, x0 + w * 0.09, y0 + h * 0.27, "LOCK", size * 0.9, marks.LOCK in lit)
    _word(painter, x0 + w * 0.30, y0 + h * 0.27, "TEST", size * 1.1, marks.TEST in lit, True)
    _bolt(painter, QRectF(x0 + w * 0.43, y0 + h * 0.205, w * 0.04, h * 0.075),
          marks.HIGH_VOLTAGE in lit)
    _digits(painter, QRectF(x0 + w * 0.50, y0 + h * 0.04, w * 0.33, h * 0.24), secondary, 4)
    _word(painter, x0 + w * 0.85, y0 + h * 0.13, view.secondary_unit or "MHz\u03a9", size * 1.1,
          bool(view.secondary_unit))
    _word(painter, x0 + w * 0.72, y0 + h * 0.355, "PASS", size, marks.PASS in lit, True)
    _word(painter, x0 + w * 0.86, y0 + h * 0.355, "FAIL", size, marks.FAIL in lit, True)
    for row, (mark, words) in enumerate(((marks.AC, "\u223f"), (marks.DC, "\u2393"),
                                         (marks.SMOOTH, "\u2248"), (marks.VFD, "VFD"))):
        _word(painter, x0 + w * 0.03, y0 + h * (0.45 + 0.11 * row), words, size * 1.25,
              mark in lit, mark == marks.VFD)
    _word(painter, x0 + w * 0.12, y0 + h * 0.50, ">", size * 1.8, beyond)  # range exceeded
    _digits(painter, QRectF(x0 + w * 0.16, y0 + h * 0.36, w * 0.62, h * 0.44), primary, 4)
    _word(painter, x0 + w * 0.82, y0 + h * 0.52, "\u0394k", size * 1.6, False)
    _word(painter, x0 + w * 0.82, y0 + h * 0.66, primary_unit or "MG\u03a9", size * 2.0,
          bool(primary_unit))
    _bar(painter, QRectF(x0 + w * 0.04, y0 + h * 0.86, w * 0.92, h * 0.09), view.bar)
    painter.restore()


def _bar(painter: QPainter, box: QRectF, reach: float | None) -> None:
    count = 61
    pitch = box.width() / count
    for index in range(count):
        on = reach is not None and index < round(reach * count)
        painter.setBrush(ON if on else GHOST)
        painter.drawRect(QRectF(box.left() + index * pitch, box.top(), pitch * 0.55,
                                box.height() * 0.45))
    painter.setBrush(ON)
    for tick in range(0, count, 6):
        painter.drawRect(QRectF(box.left() + tick * pitch, box.top() + box.height() * 0.55,
                                pitch * 0.4, box.height() * 0.35))


def _battery(painter: QPainter, box: QRectF, lit: bool) -> None:
    painter.setBrush(ON if lit else GHOST)
    painter.drawRect(box)
    painter.drawRect(QRectF(box.right(), box.top() + box.height() * 0.3, box.width() * 0.12,
                            box.height() * 0.4))


def _bolt(painter: QPainter, box: QRectF, lit: bool) -> None:
    """The flash of high voltage, inside a warning triangle as on the display."""
    painter.setBrush(ON if lit else GHOST)
    w, h, x, y = box.width(), box.height(), box.left(), box.top()
    painter.drawPolygon(QPolygonF([QPointF(x + w * 0.55, y), QPointF(x + w * 0.15, y + h * 0.58),
                                   QPointF(x + w * 0.48, y + h * 0.55), QPointF(x + w * 0.3, y + h),
                                   QPointF(x + w * 0.85, y + h * 0.4),
                                   QPointF(x + w * 0.52, y + h * 0.43)]))
