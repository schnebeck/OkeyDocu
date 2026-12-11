# OkeyDocu - okeydocu/ui/about_card.py
# What the program is, whose it is, and what its user has to know before measuring.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel

from .. import APP_NAME, TAGLINE, __version__
from ..l10n import N_, tr
from ..names import OWNERS
from .campaign_checks import ALERT
from .overlay import Overlay

WIDTH = 600
SUMMARY = N_("Guided measurements, test reports and archive.")
RIGHTS = "\u00a9 2026 Thorsten Schnebeck \u00b7 GPL-3.0-or-later"
DANGER = (
    N_("Danger to life"),
    N_("Testing electrical installations and machines is work for electrically skilled "
       "persons only, with the training, knowledge and experience the rules of their "
       "country ask for. {name} does not stand in for this qualification, for the manual "
       "of the instrument or for the safety rules of the workplace."),
)
NO_WARRANTY = (
    N_("No warranty"),
    N_("Standards, limits and test plans are researched with care. They can still be "
       "incomplete, out of date or wrong, and they are no legal advice. Whoever signs a "
       "report answers for the test. {name} comes without any warranty; liability is "
       "excluded as far as the law allows (GPL, sections 15 and 16)."),
)
NAMES = (
    N_("Names and trademarks"),
    N_("The names of instruments, makers and programs are names and trademarks of their "
       "owners. {name} is not affiliated with any of them, and none of them endorses it."),
)
ROW = '<tr><td width="48%" style="padding-right:12px">{names}</td><td>{owner}</td></tr>'
PLAIN = "<b>{heading}</b>"
WARNING = '<b style="color:{colour}">\u26a0\u2002{{heading}}</b>'.format(colour=ALERT)


class AboutCard(Overlay):
    """Name and version head the card. The notices stand between what the program does and
    whose it is: who may measure at all, what the program does not answer for, and whose the
    names are that it mentions."""

    def __init__(self, parent=None):
        super().__init__(f"{APP_NAME} {__version__}", parent, width=WIDTH)
        tagline = QLabel(TAGLINE)
        font = tagline.font()
        font.setItalic(True)
        tagline.setFont(font)
        self.body.addWidget(tagline)
        self.body.addWidget(QLabel(tr(SUMMARY)))
        self.body.addSpacing(8)
        self.danger = self._notice(DANGER, WARNING)
        self.no_warranty = self._notice(NO_WARRANTY, PLAIN)
        self.names = self._notice(NAMES, PLAIN)
        self.owners = QLabel('<table width="100%">' + "".join(
            ROW.format(names=names, owner=owner) for names, owner in OWNERS) + "</table>")
        self.owners.setTextFormat(Qt.TextFormat.RichText)
        self.owners.setWordWrap(True)
        self.body.addWidget(self.owners)
        self.body.addSpacing(8)
        rights = QLabel(RIGHTS)
        rights.setEnabled(False)
        self.body.addWidget(rights)
        self.cancel_button.hide()
        self.ok_button.setText(tr("Close"))

    def _notice(self, words: tuple[str, str], pattern: str) -> QLabel:
        """A heading that says what the notice is about, and the notice under it."""
        heading, text = words
        head = pattern.format(heading=tr(heading))
        notice = QLabel(f"{head}<br>{tr(text, name=APP_NAME)}")
        notice.setTextFormat(Qt.TextFormat.RichText)
        notice.setWordWrap(True)
        self.body.addWidget(notice)
        return notice
