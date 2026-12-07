# OkeyDocu - okeydocu/ui/campaign_header.py
# The head of the campaign page: which campaign this is, for whom and on what.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The head only names: the title of the campaign, and below it in one line the customer and
the installation, then standing back the job and the contact person. It holds no control
but the way home and stands on the window itself, without a frame: what is done with the
campaign has its place where it is done, and how the campaign is set up waits at the left
edge of the window."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QHBoxLayout, QStyle, QToolButton, QVBoxLayout, QWidget

from ..l10n import tr
from .board import UNIT
from .campaign_items import SEPARATOR, heading
from .dashboard_card import dim
from .elided_label import ElidedLabel


class CampaignHeader(QWidget):
    home_requested = Signal()

    def __init__(self):
        super().__init__()
        self.home_button = QToolButton()
        self.home_button.setIcon(QIcon.fromTheme(
            "go-home", self.style().standardIcon(QStyle.StandardPixmap.SP_DirHomeIcon)))
        self.home_button.setToolTip(tr("To the overview (Alt+Home)"))
        self.home_button.setAutoRaise(True)
        self.home_button.clicked.connect(self.home_requested)
        self.title = heading("", 15, ElidedLabel)
        self.whom = ElidedLabel()
        self.job = dim(ElidedLabel())
        top = QHBoxLayout()
        top.setSpacing(UNIT)
        top.addWidget(self.home_button)
        top.addWidget(self.title, 1)
        # The line begins where the title begins, not below the way home.
        below = QHBoxLayout()
        below.setContentsMargins(self.home_button.sizeHint().width() + UNIT, 0, 0, 0)
        below.setSpacing(0)
        below.addWidget(self.whom)
        below.addWidget(self.job, 1)
        box = QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 2 * UNIT)
        box.setSpacing(UNIT // 2)
        box.addLayout(top)
        box.addLayout(below)

    def show_campaign(self, title: str, whom: list[str], job: list[str]) -> None:
        """`whom` names customer and installation, `job` what the customer calls the work
        and who answers for it there; empty entries are left out."""
        self.title.setText(title)
        self.whom.setText(SEPARATOR.join(part for part in whom if part))
        said = SEPARATOR.join(part for part in job if part)
        self.job.setText(SEPARATOR + said if said and self.whom.text() else said)
        self.job.setVisible(bool(said))

    def text(self) -> str:
        """The line below the title as it reads."""
        return self.whom.text() + self.job.text()
