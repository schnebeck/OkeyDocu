# OkeyDocu - okeydocu/ui/campaign_header.py
# The head of the campaign workspace: which campaign, what can be done and what is left.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The head is one block of three rows. The first names the campaign and offers what can be
done with it. The second tells about it in two columns, a line each: left whom it is for and
who tests, right what is tested, where, with what and by which plan, each with the link that
changes it at the right edge. The third says what is left before the campaign can be ended."""

from __future__ import annotations

from PySide6.QtCore import QRect, Qt, Signal
from PySide6.QtGui import QIcon, QPainter
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QStyle,
    QToolButton,
    QWidget,
)

from ..l10n import N_, tr
from .board import UNIT, rule_colour
from .campaign_items import heading
from .detail_grid import DetailGrid
from .elided_label import ElidedLabel
from .framed import TEXT, Framed
from .pixel_lines import LINE, rule_below

LINES = 4  # details a column has room for
SHARES = (1, 2)  # of the width: whom the campaign is for, and what is tested with what
LISTED = 8  # blockers the tool tip of the ending button names before it trails off
END_TIP = N_("Ends and seals the campaign and files the report, signed if wanted. Nothing can be"
             " changed afterwards.")


class CampaignHeader(Framed):
    """Says which campaign this is and offers what can be done with it now."""

    tester_requested = Signal()
    instruments_requested = Signal()
    areas_requested = Signal()
    site_requested = Signal()
    noise_result_requested = Signal()
    edit_requested = Signal()
    home_requested = Signal()
    check_requested = Signal(str)  # a link in the checks: what to look at

    def __init__(self):
        super().__init__(joined=True)
        self.home_button = QToolButton()
        self.home_button.setIcon(QIcon.fromTheme(
            "go-home", self.style().standardIcon(QStyle.StandardPixmap.SP_DirHomeIcon)))
        self.home_button.setToolTip(tr("To the overview (Alt+Home)"))
        self.home_button.setAutoRaise(True)
        self.home_button.clicked.connect(self.home_requested)
        self.title = heading("", 15, ElidedLabel)
        self.edit_button = QToolButton()
        fallback = self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogDetailedView)
        self.edit_button.setIcon(QIcon.fromTheme("document-edit", fallback))
        self.edit_button.setAccessibleName(tr("Edit campaign"))
        self.edit_button.setToolTip(tr("Change title, installation and contact person"))
        self.edit_button.setAutoRaise(True)
        self.edit_button.clicked.connect(self.edit_requested)
        self.details = DetailGrid(LINES, SHARES)
        self.details.linkActivated.connect(
            lambda link: {"instruments": self.instruments_requested,
                          "areas": self.areas_requested, "site": self.site_requested,
                          "noise_result": self.noise_result_requested
                          }.get(link, self.tester_requested).emit())
        self.resume_button = QPushButton(tr("Resume measuring"))
        self.pause_button = QPushButton(tr("Pause measuring"))
        self.photos_button = QPushButton(tr("Photos …"))
        self.photos_button.setToolTip(tr("Import photos; they are assigned by the time they"
                                         " were taken."))
        self.assign_button = QPushButton(tr("Assign photos"), checkable=True)
        self.assign_button.setToolTip(tr("Show or hide the photo timeline below the table (F7)."))
        self.draft_button = QPushButton(tr("Report preview"))
        self.draft_button.setToolTip(tr("The report as it would look now. It is not valid yet."))
        self.finish_button = QPushButton(QIcon.fromTheme("object-locked"), tr("End campaign …"))
        self.finish_button.setToolTip(tr(END_TIP))
        # What is left before ending, with links to the rows concerned. The line takes the
        # width it is given; what does not fit waits in its tool tip.
        self.checks = QLabel()
        self.checks.setTextFormat(Qt.TextFormat.RichText)
        self.checks.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.checks.linkActivated.connect(self.check_requested)
        self.report_button = QPushButton(tr("Create report …"))
        self.delete_button = QPushButton(QIcon.fromTheme("edit-delete"), tr("Delete"))
        self.delete_button.setToolTip(tr("Nothing has been recorded yet. An empty campaign is"
                                         " deleted, not ended."))
        self.buttons = (self.resume_button, self.pause_button, self.photos_button,
                        self.assign_button, self.draft_button, self.finish_button,
                        self.delete_button, self.report_button)
        self.actions = QWidget()
        row = QHBoxLayout(self.actions)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(2 * UNIT)
        for button in self.buttons:
            row.addWidget(button)
            # Shown by the campaign that needs them; hidden pages keep their first layout.
            button.hide()
        top = QHBoxLayout()
        top.setSpacing(UNIT)
        top.addWidget(self.home_button)
        top.addWidget(self.title)
        top.addWidget(self.edit_button)
        top.addStretch(1)
        top.addSpacing(2 * UNIT)
        top.addWidget(self.actions)
        self.box.addLayout(top)
        for row in (self.details, self.checks):
            inset = QHBoxLayout()
            inset.setContentsMargins(TEXT, 0, TEXT, 0)
            inset.addWidget(row)
            self.box.addLayout(inset)
        # Room for the rule above what is left; the spacing of the box lies to either side.
        self.box.insertSpacing(2, LINE)

    def paintEvent(self, event) -> None:
        """The frame, and a rule from side to side above what is left."""
        super().paintEvent(event)
        if self.checks.isHidden():
            return
        above = QRect(LINE, 0, self.width() - 2 * LINE, self.checks.y() - UNIT)
        rule_below(QPainter(self), above, rule_colour(self))

    def show_blockers(self, blockers: list[str]) -> None:
        """The campaign cannot be ended while something stands in the way; the button says
        what."""
        self.finish_button.setEnabled(not blockers)
        told = blockers[:LISTED] + (["…"] if len(blockers) > LISTED else [])
        waiting = "\n".join([tr("Not possible yet:"), *told])
        self.finish_button.setToolTip(waiting if blockers else tr(END_TIP))

    def span(self, count: int | None = None) -> int | None:
        """The width of the last `count` actions on show with the room between them, of all
        without a count. None if there are fewer."""
        shown = [button for button in self.buttons if not button.isHidden()]
        taken = shown if count is None else shown[-count:]
        if not taken or (count is not None and len(shown) < count):
            return None
        return sum(button.sizeHint().width() for button in taken) + 2 * UNIT * (len(taken) - 1)
