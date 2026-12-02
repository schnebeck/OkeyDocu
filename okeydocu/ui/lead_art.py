# OkeyDocu - okeydocu/ui/lead_art.py
# A test lead as it is plugged in: plug over its socket row, grey lead, probe on its terminal.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The lead leaves the plug to the left, runs down a lane of its own beside the socket field
and reaches the probe from the side the terminal is approached from. Lanes are ordered like
the rows, the first row outermost, so that no two leads cross. `progress` from 0 to 1 draws
the lead as it is laid: the plug first, the lead growing towards the probe, the probe last.
Where the order of plugs and terminals forces two leads to cross, the later one bridges the
earlier one, with a light rim like a crossing in a cable plan. A current clamp is laid the same
way: a round plug over its socket, and the clamp closed around its conductor in place of a
probe."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QPainter, QPainterPath, QPen

from ..devices.guide import CLAMP, PROBE, REMOTE
from .test_objects import Anchor

LEAD, EDGE, PLUG = QColor("#8d949b"), QColor("#5f666d"), QColor("#b4bac0")
HALO = QColor(238, 241, 244, 230)  # a lead laid later runs visibly over one laid before
BUTTON = QColor("#e0a800")  # the TEST button on the grip of a remote probe
SHAFT, TIP, INK = QColor("#3a3f45"), QColor("#e9ebed"), QColor("#1f2933")
BEND = 14
REACH = 64  # from the tip of a probe, or the conductor in a clamp, to the end of the handle
JAWS = 15  # radius of a clamp's jaws
SAMPLES = 80


def route(start: QPointF, lane: float, anchor: Anchor, depth: float) -> QPainterPath:
    """From the plug to the end of the probe's handle; `depth` keeps leads that approach
    from the same side apart where they turn."""
    grip = QPointF(anchor.point.x(), anchor.point.y() + anchor.side * REACH)
    turn = grip.y() + anchor.side * depth
    path = QPainterPath(start)
    path.lineTo(lane + BEND, start.y())
    path.quadTo(lane, start.y(), lane, start.y() + BEND)
    path.lineTo(lane, turn - BEND)
    path.quadTo(lane, turn, lane + BEND, turn)
    path.lineTo(grip.x() - BEND, turn)
    path.quadTo(grip.x(), turn, grip.x(), turn - anchor.side * BEND)
    path.lineTo(grip)
    return path


def route_up(start: QPointF, drop: float, lane: float, anchor: Anchor,
             depth: float) -> QPainterPath:
    """From a jack at the foot of an upright meter: down out of the jack by `drop`, across to
    the lane beside the meter, then to the end of the probe's handle as `route` does."""
    grip = QPointF(anchor.point.x(), anchor.point.y() + anchor.side * REACH)
    turn = grip.y() + anchor.side * depth
    low = start.y() + drop
    path = QPainterPath(start)
    path.lineTo(start.x(), low - BEND)
    path.quadTo(start.x(), low, start.x() + BEND, low)
    path.lineTo(lane - BEND, low)
    up = -1 if turn < low else 1
    path.quadTo(lane, low, lane, low + up * BEND)
    path.lineTo(lane, turn - up * BEND)
    path.quadTo(lane, turn, lane + BEND, turn)
    path.lineTo(grip.x() - BEND, turn)
    path.quadTo(grip.x(), turn, grip.x(), turn - anchor.side * BEND)
    path.lineTo(grip)
    return path


def partial(path: QPainterPath, fraction: float) -> QPainterPath:
    """The first `fraction` of a path, as laid out so far."""
    if fraction >= 1:
        return path
    cut = QPainterPath(path.pointAtPercent(0))
    for step in range(1, int(SAMPLES * fraction) + 1):
        cut.lineTo(path.pointAtPercent(path.percentAtLength(path.length() * step / SAMPLES)))
    return cut


def paint_plug(painter: QPainter, plug: QRectF, marking: str, round_one: bool = False,
               color: str = "") -> None:
    """Over a row of sockets, or with `round_one` over a single round socket; a plug in the
    colour of its lead, where the lead has one, carries a light marking."""
    painter.setPen(QPen(EDGE, 1.5))
    painter.setBrush(QColor(color) if color else PLUG)
    if round_one:
        painter.drawEllipse(plug)
    else:
        painter.drawRoundedRect(plug, 7, 7)
    bold = QFont(painter.font())
    bold.setBold(True)
    for _ in range(8):  # smaller, down to about two thirds, until the marking fits the plug
        if QFontMetricsF(bold).horizontalAdvance(marking) <= plug.width() - 6:
            break
        bold.setPointSizeF(bold.pointSizeF() * 0.95)
    painter.setFont(bold)
    painter.setPen(QColor("#f2f4f5") if color else INK)
    painter.drawText(plug, Qt.AlignmentFlag.AlignCenter, marking)


def paint_probe(painter: QPainter, anchor: Anchor, marking: str, left: bool,
                narrow: bool = False, button: bool = False) -> None:
    """The marking stands beside the grip, left of it with `left`. `narrow` breaks it into
    two lines, so it fits between probes on neighbouring terminals. A remote probe has a
    thicker grip with its TEST button under the thumb, near the guard."""
    tip, side = anchor.point, anchor.side
    guard = QPointF(tip.x(), tip.y() + side * 18)
    grip_y = tip.y() + side * REACH
    half = 9 if button else 7
    handle = QRectF(tip.x() - half, min(guard.y(), grip_y), 2 * half, abs(grip_y - guard.y()))
    painter.setPen(QPen(EDGE, 1.2))
    painter.setBrush(PLUG)
    painter.drawRoundedRect(handle, 5, 5)
    painter.drawEllipse(guard, 11 + half - 7, 4)
    if button:
        painter.setBrush(BUTTON)
        painter.drawRoundedRect(QRectF(tip.x() - 6, guard.y() + side * 16 - 6, 12, 12), 3, 3)
    painter.setPen(QPen(SHAFT, 3))
    painter.drawLine(guard, tip)
    painter.setPen(QPen(TIP, 2))
    painter.drawLine(QPointF(tip.x(), tip.y() + side * 6), tip)
    painter.setPen(INK)
    width, height, gap = (30, 32, 3) if narrow else (90, 20, 6)
    x = handle.left() - gap - width if left else handle.right() + gap
    align = Qt.AlignmentFlag.AlignRight if left else Qt.AlignmentFlag.AlignLeft
    where = QRectF(x, handle.center().y() - height / 2, width, height)
    text = marking.replace(" ", "\n") if narrow else marking
    painter.drawText(where, align | Qt.AlignmentFlag.AlignVCenter, text)


def paint_clamp(painter: QPainter, anchor: Anchor) -> None:
    """A current clamp closed around the conductor at the anchor, its handle towards the lead."""
    centre, side = anchor.point, anchor.side
    end = centre.y() + side * REACH
    handle = QRectF(centre.x() - 10, min(centre.y() + side * JAWS, end), 20, REACH - JAWS)
    painter.setPen(QPen(EDGE, 1.2))
    painter.setBrush(PLUG)
    painter.drawRoundedRect(handle, 6, 6)
    painter.setPen(QPen(SHAFT, 5))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawEllipse(centre, JAWS, JAWS)


def paint_lead(painter: QPainter, plug: QRectF, marking: str, path: QPainterPath,
               anchor: Anchor, probe: str, left: bool, progress: float,
               narrow: bool = False, tool: str = PROBE, color: str = "",
               banana: bool = False) -> None:
    """`color` is the lead's own, where it has one; `banana` plugs it round into a jack."""
    if progress <= 0:
        return
    laid = partial(path, min(progress / 0.85, 1.0))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for color, width in ((HALO, 12), (QColor(color) if color else LEAD, 6)):
        pen = QPen(color, width)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawPath(laid)
    paint_plug(painter, plug, marking, tool == CLAMP or banana, color if banana else "")
    if progress >= 0.85 and tool == CLAMP:
        paint_clamp(painter, anchor)
    elif progress >= 0.85:
        paint_probe(painter, anchor, probe, left, narrow, tool == REMOTE)
