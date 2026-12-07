# OkeyDocu - okeydocu/ui/closing_row.py
# The row below the work of a campaign: what is left, and the way to its end.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A campaign is worked from the top of the window to its bottom: named, measured, ended. The
row that ends it therefore stands below the measurements. Its left says what is left before
the campaign can be ended, each entry leading to the rows concerned; its right holds what is
made of the campaign: the result of an inspection area, the report, the end."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QHBoxLayout, QPushButton, QSizePolicy

from ..l10n import N_, tr
from .board import UNIT, row_height
from .elided_label import FadingLabel
from .framed import TEXT, Framed

LISTED = 8  # blockers the tool tip of the ending button names before it trails off
END_TIP = N_("Ends and seals the campaign and files the report, signed if wanted. Nothing can be"
             " changed afterwards.")


def _quiet(icon: str, text: str) -> QPushButton:
    """A step that changes nothing stands back behind the one that ends the campaign."""
    button = QPushButton(QIcon.fromTheme(icon), text)
    button.setFlat(True)
    return button


class ClosingRow(Framed):
    check_requested = Signal(str)  # a link in what is left: what to look at

    def __init__(self):
        super().__init__(top=False)
        # The line takes the width it is given; what does not fit fades out and waits in
        # its tool tip.
        self.checks = FadingLabel()
        self.checks.setTextFormat(Qt.TextFormat.RichText)
        self.checks.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.checks.setMinimumHeight(row_height())
        self.checks.linkActivated.connect(self.check_requested)
        self.result_button = _quiet("office-chart-bar", tr("Result …"))
        self.result_button.setToolTip(tr("What the noise measurements of the campaign come to."))
        self.draft_button = _quiet("document-preview", tr("Report preview"))
        self.draft_button.setToolTip(tr("The report as it would look now. It is not valid yet."))
        self.finish_button = QPushButton(QIcon.fromTheme("object-locked"),
                                         tr("End campaign …"))
        self.finish_button.setToolTip(tr(END_TIP))
        self.delete_button = QPushButton(QIcon.fromTheme("edit-delete"), tr("Delete"))
        self.delete_button.setToolTip(tr("Nothing has been recorded yet. An empty campaign is"
                                         " deleted, not ended."))
        self.report_button = QPushButton(tr("Create report …"))
        self.buttons = (self.result_button, self.draft_button, self.finish_button,
                        self.delete_button, self.report_button)
        row = QHBoxLayout()
        row.setContentsMargins(TEXT, 0, 0, 0)
        row.setSpacing(2 * UNIT)
        row.addWidget(self.checks, 1)
        for button in self.buttons:
            row.addWidget(button)
            # Shown by the campaign that needs them; hidden pages keep their first layout.
            button.hide()
        self.box.addLayout(row)

    def show_blockers(self, blockers: list[str]) -> None:
        """The campaign cannot be ended while something stands in the way; the button says
        what."""
        self.finish_button.setEnabled(not blockers)
        told = blockers[:LISTED] + (["…"] if len(blockers) > LISTED else [])
        waiting = "\n".join([tr("Not possible yet:"), *told])
        self.finish_button.setToolTip(waiting if blockers else tr(END_TIP))
