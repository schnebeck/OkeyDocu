# OkeyDocu - okeydocu/ui/measuring_cards_overlay.py
# The measuring cards: one per function, to look up and to print.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The functions stand in a list at the left, narrowed by what is typed above it; the card of the
one chosen stands beside it. "PDF ..." writes every card, one to a page, to take along."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QMarginsF, Qt
from PySide6.QtGui import QPageLayout, QPageSize, QPdfWriter, QTextDocument
from PySide6.QtWidgets import (
    QFileDialog, QHBoxLayout, QLineEdit, QListWidget, QListWidgetItem, QPushButton,
    QTextBrowser, QVBoxLayout,
)

from ..l10n import tr
from .measuring_cards import card, card_functions, card_html
from .overlay import Overlay

KEY = Qt.ItemDataRole.UserRole


def write_cards(path: Path, functions: list[str]) -> None:
    """Every card on a page of its own, A4."""
    pages = "".join(card_html(card(function), new_page=index > 0)
                    for index, function in enumerate(functions))
    document = QTextDocument()
    document.setHtml(pages)
    writer = QPdfWriter(str(path))
    writer.setPageLayout(QPageLayout(QPageSize(QPageSize.PageSizeId.A4),
                                     QPageLayout.Orientation.Portrait, QMarginsF(18, 18, 18, 18),
                                     QPageLayout.Unit.Millimeter))
    document.print_(writer)


class MeasuringCardsOverlay(Overlay):
    def __init__(self, parent=None, function: str | None = None):
        super().__init__(tr("Measuring cards"), parent, width=900)
        self.search = QLineEdit()
        self.search.setPlaceholderText(tr("Search \u2026"))
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self._filter)
        self.functions = QListWidget()
        self.functions.setFixedWidth(280)
        self.functions.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        for key in card_functions():
            item = QListWidgetItem(card(key).title)
            item.setData(KEY, key)
            self.functions.addItem(item)
        self.functions.currentItemChanged.connect(lambda item, _: self._show(item))
        self.shown = QTextBrowser()
        self.shown.setMinimumHeight(420)
        left = QVBoxLayout()
        left.addWidget(self.search)
        left.addWidget(self.functions, 1)
        row = QHBoxLayout()
        row.addLayout(left)
        row.addWidget(self.shown, 1)
        self.body.addLayout(row)
        self.pdf_button = self.footer.add_leading(QPushButton(tr("PDF \u2026")))
        self.pdf_button.clicked.connect(self._pdf)
        self.cancel_button.hide()
        self.ok_button.setText(tr("Close"))
        self.choose(function)

    def choose(self, function: str | None) -> None:
        for row in range(self.functions.count()):
            if self.functions.item(row).data(KEY) == function or function is None:
                self.functions.setCurrentRow(row)
                return

    def _show(self, item) -> None:
        self.shown.setHtml(card_html(card(item.data(KEY))) if item is not None else "")

    def _filter(self, typed: str) -> None:
        words = typed.casefold().split()
        for row in range(self.functions.count()):
            item = self.functions.item(row)
            item.setHidden(not all(word in item.text().casefold() for word in words))

    def _pdf(self) -> None:
        name, _ = QFileDialog.getSaveFileName(self, tr("Measuring cards"),
                                              tr("measuring-cards") + ".pdf", "PDF (*.pdf)")
        if name:
            write_cards(Path(name), [self.functions.item(row).data(KEY)
                                     for row in range(self.functions.count())])
