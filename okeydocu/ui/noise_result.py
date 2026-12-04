# OkeyDocu - okeydocu/ui/noise_result.py
# The card of the noise emission at the workplaces: every step of EN ISO 11202 as figures.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""One row per workplace and operating state, from the averaged readings over the
corrections to the result, its grade and uncertainty; below, what is to be declared and the
departures from the norms. The report says the same (`campaign/noise_summary.py`)."""

from __future__ import annotations

from html import escape

from PySide6.QtWidgets import QHeaderView, QLabel, QTableWidget, QTableWidgetItem

from ..campaign.noise_summary import declarations, headers, power_headers, power_lines, \
    power_rows, result_rows
from ..l10n import tr
from .overlay import Overlay


class NoiseResultOverlay(Overlay):
    def __init__(self, app, campaign_id: int, parent=None):
        super().__init__(tr("Noise emission"), parent, width=1000)
        workplaces = result_rows(app.service, campaign_id)
        if workplaces or not power_rows(app.service, campaign_id):
            self.body.addWidget(_table(headers(), workplaces), 1)
        power = power_rows(app.service, campaign_id)
        if power:
            self.body.addWidget(QLabel(f"<b>{escape(tr('Sound power'))}</b>"))
            self.body.addWidget(_table(power_headers(), power), 1)
        lines = declarations(app.service, campaign_id) + \
            power_lines(app.service, campaign_id) + app.service.area_departures(campaign_id)
        notes = QLabel("<br>".join(escape(line) for line in lines))
        notes.setWordWrap(True)
        self.body.addWidget(notes)
        self.cancel_button.hide()
        self.ok_button.setText(tr("Close"))


def _table(names: list[str], rows: list[list[str]]) -> QTableWidget:
    table = QTableWidget(len(rows), len(names))
    table.setHorizontalHeaderLabels(names)
    table.verticalHeader().hide()
    table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    for row, cells in enumerate(rows):
        for column, text in enumerate(cells):
            table.setItem(row, column, QTableWidgetItem(text))
    header = table.horizontalHeader()
    header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
    return table
