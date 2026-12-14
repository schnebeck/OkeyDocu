# OkeyDocu - okeydocu/ui/bench_view.py
# The bench of a guided measurement: front panel above, test point below, test leads between.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The leads are laid one after the other in the order the guide places the probes, each
plug's row pulsing while its lead is laid. The leads are painted by a transparent layer above
panel and test point, so they can run across both. Where the panel moves in or out, the whole
layer is painted again: a repaint of the panel alone would leave the leads over the test point
where they ran before."""

from __future__ import annotations

from dataclasses import replace

from PySide6.QtCore import QEasingCurve, QPointF, QRectF, Qt, QVariantAnimation
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

from ..devices.guide import CLAMP, REMOTE, Guide, Lead
from ..l10n import tr
from .front_panel import FrontPanel
from .lead_art import paint_lead, route, route_up
from .test_object_parts import TITLE
from .test_objects import DRAWINGS

LAY_MS = 900  # one lead
OBJECT_ROOM = 310  # height kept for the test point, its probes and the turns of the leads
PANEL_LEAST = 0.5  # of the height, which the panel gets even where that room is short
LANE_GAP = 28  # between two lanes beside the socket field
PLUG = (124, 40)  # plug size in panel units, over all three sockets of a row
CROWDED = 64  # a marking in one line needs this much room to the next probe
UPRIGHT_GAP = 70  # between an upright meter and the test point, room for the lanes
DRAWN_WIDTH, DRAWN_HEIGHT = 560, 300  # the least room a test point drawing is made for
UPRIGHT_TOP = 0.22  # of the bench's height, where the test point stands beside a meter


class _Leads(QWidget):
    def __init__(self, bench: "BenchView"):
        super().__init__(bench)
        self.bench = bench
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.bench.paint_leads(painter)


class BenchView(QWidget):
    def __init__(self, drawing, parent=None):
        super().__init__(parent)
        self.panel = FrontPanel(drawing, self)
        self.leads_layer = _Leads(self)
        self.panel.viewed.connect(lambda: self.leads_layer.update())
        self.guide: Guide | None = None
        self.data: list[str] = []
        self.poles = 2
        self.n_left = False
        self.anchors: dict = {}
        self.progress = 0.0
        self._lay = QVariantAnimation(self, startValue=0.0)
        self._lay.setEasingCurve(QEasingCurve.Type.Linear)
        self._lay.valueChanged.connect(self._laid)
        self.setMinimumSize(640, 520)

    def show_guide(self, guide: Guide, data: list[str], poles: int = 2,
                   n_left: bool = False) -> None:
        """`data` is what the test point states of itself, such as rated residual current
        and type of an RCD; `poles` and `n_left` how its terminals are laid out."""
        self.guide, self.data, self.poles, self.n_left = guide, data, poles, n_left
        self.panel.turn_to(guide.selector)
        self.progress = 0.0
        self.update()

    def lay_leads(self) -> None:
        if self.guide is None:
            return
        count = len(self.guide.leads)
        self._lay.stop()
        self._lay.setStartValue(0.0)
        self._lay.setEndValue(float(count))
        self._lay.setDuration(LAY_MS * count)
        self._lay.start()

    def clear_leads(self) -> None:
        """No lead plugged in, as before the leads station."""
        self._lay.stop()
        self.progress = 0.0
        self.panel.point_at()
        self.update()
        self.leads_layer.update()

    def finish(self) -> None:
        """Every lead laid at once, for a tester who goes on without watching."""
        self._lay.stop()
        self._laid(float(len(self.guide.leads)) if self.guide else 0.0)

    def _laid(self, value) -> None:
        self.progress = float(value)
        if self.guide is not None:
            started = [lead.row for lead in self.guide.leads[:int(self.progress) + 1]]
            self.panel.point_at(*started)
        self.update()
        self.leads_layer.update()

    # Layout and painting --------------------------------------------------------

    @property
    def upright(self) -> bool:
        return self.panel.drawing.upright

    def resizeEvent(self, _event) -> None:
        if self.upright:  # the meter at the left, as tall as the bench, the test point beside
            box = self.panel.front.viewBoxF()
            width = min(int(self.height() * box.width() / box.height()), self.width() // 2)
            self.panel.setGeometry(0, 0, width, self.height())
        else:
            room = max(self.height() - OBJECT_ROOM, int(self.height() * PANEL_LEAST))
            height = min(int(self.width() * 725 / 1040), room)
            self.panel.setGeometry(0, 0, self.width(), height)
        self.leads_layer.setGeometry(self.rect())
        self.leads_layer.raise_()

    def object_box(self) -> QRectF:
        if self.upright:
            left = self.panel.width() + UPRIGHT_GAP
            return QRectF(left, 6, self.width() - left - 6, self.height() - 12)
        top = self.panel.height() + 20
        return QRectF(self.width() * 0.04, top, self.width() * 0.92, self.height() - top - 6)

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        box = self.object_box()
        painter.setPen(QPen(QColor("#9aa5ae"), 1.5))
        painter.setBrush(QColor("#ffffff"))
        painter.drawRoundedRect(box, 10, 10)
        if self.guide is None:
            return
        draw = DRAWINGS[self.guide.test_object]
        scale = min(1.0, box.width() / DRAWN_WIDTH)  # drawings are made for a wide bench
        top = box.topLeft() + QPointF(0, box.height() * UPRIGHT_TOP if self.upright else 0)
        painter.save()
        painter.translate(top)
        painter.scale(scale, scale)
        drawn = QRectF(0, 0, box.width() / scale, min(box.height() / scale, DRAWN_HEIGHT))
        found = draw(painter, drawn, self.data, self.poles, self.n_left, self.guide.live)
        painter.restore()
        self.anchors = {key: replace(anchor, point=top + anchor.point * scale)
                        for key, anchor in found.items()}
        painter.setPen(QColor("#1f2933"))
        words = box.adjusted(box.width() * 0.72, 16, -12, 0) if scale == 1.0 else \
            QRectF(box.left() + 16, box.top() + 16, box.width() - 32, 80)
        begin = self.anchors.get(TITLE)
        if begin is not None:  # the drawing names where the words begin, they stay at the top
            words.setLeft(begin.point.x())
        painter.drawText(words, Qt.AlignmentFlag.AlignLeft | Qt.TextFlag.TextWordWrap,
                         tr(self.guide.test_point))

    def paint_leads(self, painter: QPainter) -> None:
        if self.guide is None or not self.anchors:
            return
        if self.upright:
            self._paint_jack_leads(painter)
            return
        scale = self.panel._frame()[0]
        field = self.panel.part_rect("socket-1").left()
        rows = sorted({lead.row for lead in self.guide.leads})
        # Leads reaching their terminal from the same side turn the further out the further
        # right it is, so a lead passing another probe never crosses that probe's lead.
        below = self._side(1)
        above = self._side(-1)
        for index, lead in enumerate(self.guide.leads):
            anchor = self.anchors[lead.terminal]
            plug = self._plug(lead, scale)
            lane = field - LANE_GAP * (len(rows) - rows.index(lead.row))
            same = below if lead in below else above
            depth = 18 + 16 * same.index(lead)
            path = route(QPointF(plug.left(), plug.center().y()), lane, anchor, depth)
            left = anchor.mark_left or (len(same) > 1 and lead is same[0])
            paint_lead(painter, plug, lead.plug, path, anchor, lead.probe, left,
                       self.progress - index, self._crowded(same), lead.tool)

    def _paint_button_plug(self, painter: QPainter, lead: Lead, jack: QRectF) -> None:
        """The plug of a remote probe reaches over the contacts of its TEST button above the
        jack, one moulded body in the lead's colour."""
        contacts = lead.row.replace("jack-", "contacts-")
        if not self.panel.front.elementExists(contacts):
            return
        top = self.panel.part_rect(contacts)
        body = QRectF(top.left() + 2, top.top() + 2, top.width() - 4,
                      jack.center().y() - top.top())
        painter.setPen(QPen(QColor("#1d1f22"), 1.5))
        painter.setBrush(QColor(lead.color or "#b4bac0").darker(115))
        painter.drawRoundedRect(body, 7, 7)

    def _paint_jack_leads(self, painter: QPainter) -> None:
        """Banana plugs in the jacks at the meter's foot; each lead drops out of its jack,
        the further right the jack the lower, so leads cross in one place at most, and runs
        to the lane beside the meter."""
        jacks = list(self.panel.drawing.jacks)
        lane = self.panel.width() + UPRIGHT_GAP / 2
        below, above = self._side(1), self._side(-1)
        for index, lead in enumerate(self.guide.leads):
            anchor = self.anchors[lead.terminal]
            jack = self.panel.part_rect(lead.row)
            plug = jack.adjusted(jack.width() * 0.12, jack.height() * 0.12,
                                 -jack.width() * 0.12, -jack.height() * 0.12)
            same = below if lead in below else above
            depth = 18 + 16 * same.index(lead)
            drop = jack.height() * 0.9 + 14 * (len(jacks) - jacks.index(lead.row))
            path = route_up(plug.center(), drop, lane - 10 * index, anchor, depth)
            left = anchor.mark_left or (len(same) > 1 and lead is same[0])
            if lead.tool == REMOTE and self.progress - index > 0:
                self._paint_button_plug(painter, lead, jack)
            paint_lead(painter, plug, lead.plug, path, anchor, tr(lead.probe), left,
                       self.progress - index, self._crowded(same), lead.tool, lead.color,
                       banana=True)

    def _plug(self, lead: Lead, scale: float) -> QRectF:
        """The plug of a lead: over all three sockets of its row, or over the single socket a
        clamp has."""
        row = self.panel.part_rect(lead.row)
        if lead.tool == CLAMP:
            return row.adjusted(-2 * scale, -2 * scale, 2 * scale, 2 * scale)
        return QRectF(row.left() - 4 * scale, row.top() - 3 * scale,
                      PLUG[0] * scale, PLUG[1] * scale)

    def _crowded(self, same: list) -> bool:
        """Whether a probe's marking would run into the probe right of it. The first probe
        from the left carries its marking on its left, so only those after it count."""
        places = [self.anchors[lead.terminal].point.x() for lead in same]
        return any(right - left < CROWDED for left, right in zip(places[1:], places[2:]))

    def _side(self, side: int) -> list:
        """The leads reaching their terminal from `side`, left to right."""
        return sorted((lead for lead in self.guide.leads
                       if self.anchors[lead.terminal].side == side),
                      key=lambda lead: self.anchors[lead.terminal].point.x())
