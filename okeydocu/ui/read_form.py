# OkeyDocu - okeydocu/ui/read_form.py
# The figures of a meter read by eye, typed in as its display shows them.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""One row per figure the guide reads off: the number as shown, a ">" where the display shows
its range exceeded, and the unit the display shows it in. A figure that bounds the measurement
has a limit beside it, proposed where the guide or the element gives one; the verdict follows
from figure and limit. A number outside what the meter can show at all is refused, so a slip
of the finger does not go into the record. Where the guide is measured pair by pair of
conductors, the pair comes first: the next one still open is offered, those stored are ticked,
and the reading carries its pair."""

from __future__ import annotations

import uuid
from datetime import datetime

from PySide6.QtWidgets import QComboBox, QGridLayout, QLabel, QLineEdit, QWidget

from ..devices.guide import LOWER, Readout
from ..l10n import tr
from ..model import CONDUCTOR, OPERATING_STATE, POSITION, MeterMeasurement, Parameter, \
    Quantity, ResultValue, Verdict
from ..vocabulary import result_markup

PREFIXES = {"G": 1e9, "M": 1e6, "k": 1e3, "m": 1e-3, "": 1.0}


def _number(text: str) -> tuple[str, float | None]:
    """The qualifier and the number of what was typed: "> 550", "0,123" or "-12"."""
    text = text.strip().replace(" ", "")
    qualifier = text[0] if text[:1] in "<>" else ""
    try:
        return qualifier, float(text.lstrip("<>").replace(",", "."))
    except ValueError:
        return qualifier, None


def _base(number: float, unit: str) -> float:
    prefix = unit[0] if len(unit) > 1 and unit[0] in PREFIXES else ""
    return number * PREFIXES[prefix]


def _raw(number: float, unit: str, qualifier: str = "") -> str:
    return f"{qualifier}{number:g}{unit}"


class ReadForm(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.readouts: tuple[Readout, ...] = ()
        self.rows: list[tuple[QLineEdit, QComboBox, QLineEdit | None]] = []
        self.path = QComboBox()  # the pair of conductors, where measured pair by pair
        self.path_key = CONDUCTOR  # or POSITION, read position by position
        self.state = QComboBox()  # the machine's operating state, where the guide asks it
        self.state.setEditable(True)
        self.state.lineEdit().setPlaceholderText(tr("such as full load, 50 Hz"))
        self.status = QLabel()
        self.status.setWordWrap(True)

    def show_readouts(self, readouts: tuple[Readout, ...], limits: dict[str, str],
                      paths: tuple[str, ...] = (), states: list[str] | None = None,
                      path_key: str = CONDUCTOR) -> None:
        """`limits` proposes a limit by result key, with its unit, where the element gives
        one; the guide's own proposal stands otherwise. `paths` are the pairs of conductors
        to measure one by one. `states`, where given, are the operating states typed in so
        far: one is chosen or a new one typed, the last one offered first."""
        while self.grid.count():
            item = self.grid.takeAt(0)
            if item.widget() is not None and item.widget() not in (self.status, self.path,
                                                                   self.state):
                item.widget().deleteLater()
        self.readouts, self.rows, self.path_key = readouts, [], path_key
        self.path.clear()
        for path in paths:
            self.path.addItem(path, path)
        self.path.setVisible(bool(paths))
        self.state.clear()
        self.state.addItems(list(reversed(states or [])))
        self.state.setVisible(states is not None)
        first = 0
        if paths:
            self.grid.addWidget(QLabel(tr("Conductors") if path_key == CONDUCTOR
                                       else tr("Microphone position")), first, 0)
            self.grid.addWidget(self.path, first, 1, 1, 2)
            first += 1
        if states is not None:
            self.grid.addWidget(QLabel(tr("Operating state")), first, 0)
            self.grid.addWidget(self.state, first, 1, 1, 4)
            first += 1
        for row, readout in enumerate(readouts, first):
            label = QLabel(result_markup(readout.key) or tr(readout.label))
            value = QLineEdit()
            value.setPlaceholderText(tr("as shown") if not readout.optional else tr("if shown"))
            unit = QComboBox()
            unit.addItems(list(readout.units))
            unit.setVisible(any(readout.units))
            self.grid.addWidget(label, row, 0)
            self.grid.addWidget(value, row, 1)
            self.grid.addWidget(unit, row, 2)
            limit = None
            if readout.limit:
                limit = QLineEdit(limits.get(readout.key, readout.proposed))
                limit.setPlaceholderText(tr("no limit"))
                sign = QLabel("\u2265" if readout.limit == LOWER else "\u2264")
                self.grid.addWidget(sign, row, 3)
                self.grid.addWidget(limit, row, 4)
            self.rows.append((value, unit, limit))
        self.grid.addWidget(self.status, first + len(readouts), 0, 1, 5)
        self.status.setText("")
        if self.rows:
            self.rows[0][0].setFocus()

    def measurement(self, function: str) -> MeterMeasurement | None:
        """What was typed in as a measurement, or None with the reason in the status line."""
        results, verdicts = [], []
        state = self.state.currentText().strip() if self.state.isVisibleTo(self) else ""
        if self.state.isVisibleTo(self) and not state:
            self.status.setText(tr("{name} is missing.", name=tr("Operating state")))
            return None
        for readout, (value, unit, limit) in zip(self.readouts, self.rows):
            if not value.text().strip():
                if readout.optional:
                    continue
                self.status.setText(tr("{name} is missing.", name=tr(readout.label)))
                return None
            qualifier, number = _number(value.text())
            shown = unit.currentText()
            if number is None:
                self.status.setText(tr("{name}: not a number.", name=tr(readout.label)))
                return None
            base = _base(number, shown)
            if (readout.least is not None and base < readout.least) or \
                    (readout.most is not None and base > readout.most):
                self.status.setText(tr("{name}: the meter cannot show {value}.",
                                       name=tr(readout.label), value=f"{number:g} {shown}"))
                return None
            verdict, lower, upper = Verdict.NOT_EVALUATED, "", ""
            bound = Quantity.parse(limit.text().replace(",", ".").replace(" ", "")) \
                if limit is not None and limit.text().strip() else None
            if bound is not None and bound.base_value is not None:
                if readout.limit == LOWER:
                    lower = ">" + bound.raw
                    ok = base >= bound.base_value or qualifier == ">"
                else:
                    upper = "<" + bound.raw
                    ok = base <= bound.base_value and qualifier != ">"
                verdict = Verdict.PASSED if ok else Verdict.FAILED
                verdicts.append(verdict)
            results.append(ResultValue(readout.key, tr(readout.label),
                                       Quantity.parse(_raw(number, shown, qualifier)), verdict,
                                       lower, upper))
        overall = Verdict.FAILED if Verdict.FAILED in verdicts else \
            Verdict.PASSED if verdicts else Verdict.NOT_EVALUATED
        moment = datetime.now().replace(microsecond=0)
        path = self.path.currentData() if self.path.count() else None
        parameters = ((Parameter(self.path_key, path),) if path else ()) + \
            ((Parameter(OPERATING_STATE, state),) if state else ())
        return MeterMeasurement(str(uuid.uuid4()), function, moment, overall,
                                results=tuple(results), parameters=parameters)

    def tick(self, done: set[str]) -> str | None:
        """Ticks the pairs stored and offers the next one still open; None when none is."""
        open_ = None
        for index in range(self.path.count()):
            path = self.path.itemData(index)
            self.path.setItemText(index, f"\u2713 {path}" if path in done else path)
            if open_ is None and path not in done:
                open_ = index
        if open_ is not None:
            self.path.setCurrentIndex(open_)
        return self.path.itemData(open_) if open_ is not None else None

    def clear(self) -> None:
        """Ready for the next reading at the same test point, such as the next conductor."""
        for value, _unit, _limit in self.rows:
            value.clear()
        if self.rows:
            self.rows[0][0].setFocus()
