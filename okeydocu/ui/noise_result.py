# OkeyDocu - okeydocu/ui/noise_result.py
# The card of the noise emission at the workplaces: every step of EN ISO 11202 as figures.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""One row per workplace and operating state, from the averaged readings over the
corrections to the result, its grade and uncertainty. Below, what the Machinery Regulation
asks to be declared (annex III, 1.7.4.2): the level at the workplace where it exceeds
70 dB(A), else that it does not; the peak where it exceeds 130 dB(C)."""

from __future__ import annotations

from html import escape

from PySide6.QtWidgets import QHeaderView, QLabel, QTableWidget, QTableWidgetItem

from ..campaign.workplace_eval import workplace_results
from ..l10n import N_, tr, value_text
from .overlay import Overlay

DECLARE_LEVEL, DECLARE_PEAK = 70.0, 130.0
WORDS = (N_("Workplace"), N_("Operating state"))  # the other heads are symbols
COLUMNS = (*WORDS, "n", "L'pA", "L''pA", "\u0394L", "K1", "K3", "LpA", "LpCpeak",
           N_("Grade"), "U")


def _db(value: float | None) -> str:
    return "\u2013" if value is None else value_text(f"{value:.1f}")


class NoiseResultOverlay(Overlay):
    def __init__(self, app, campaign_id: int, parent=None):
        super().__init__(tr("Noise emission at the workplaces"), parent, width=1000)
        results = workplace_results(app.service, campaign_id)
        table = QTableWidget(len(results), len(COLUMNS))
        table.setHorizontalHeaderLabels([tr(name) if name in (*WORDS, "Grade") else name
                                         for name in COLUMNS])
        table.verticalHeader().hide()
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        lines = []
        for row, found in enumerate(results):
            place = app.db.asset(found.place)["name"]
            cells = (place, found.state, str(len(found.machine)), _db(found.level),
                     _db(found.background_level), _db(found.difference), _db(found.k1),
                     _db(found.k3), _db(found.result), _db(found.peak),
                     str(found.grade) if found.grade else "\u2013", _db(found.uncertainty))
            for column, text in enumerate(cells):
                table.setItem(row, column, QTableWidgetItem(text))
            lines += self._notes(place, found)
        header = table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        notes = QLabel("<br>".join(escape(line) for line in lines) or "")
        notes.setWordWrap(True)
        departures = app.service.area_departures(campaign_id)
        self.body.addWidget(table, 1)
        self.body.addWidget(notes)
        if departures:
            self.body.addWidget(QLabel("<br>".join(escape(text) for text in departures)))
        self.cancel_button.hide()
        self.ok_button.setText(tr("Close"))

    @staticmethod
    def _notes(place: str, found) -> list[str]:
        where = f"{place}, {found.state}" if found.state else place
        lines = []
        if found.result is not None:
            level = round(found.result + 0.4999)  # declared in whole decibels, rounded up
            lines.append(tr("{where}: LpA = {level} dB(A)", where=where, level=level)
                         if found.result > DECLARE_LEVEL else
                         tr("{where}: LpA does not exceed 70 dB(A)", where=where))
        if found.peak is not None and found.peak > DECLARE_PEAK:
            lines.append(tr("{where}: LpCpeak = {level} dB(C)", where=where,
                            level=_db(found.peak)))
        if found.difference is not None and found.difference < 3:
            lines.append(tr("{where}: background noise too close, the result is an upper"
                            " bound", where=where))
        if len(found.machine) < 2:
            lines.append(tr("{where}: one reading only, \u03c3omc taken as 0.5 dB",
                            where=where))
        return lines
