# OkeyDocu - okeydocu/ui/context_help.py
# Help for the place in the program F1 is pressed at.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""F1 opens a narrow window beside the window it is pressed in and shows help for the place
there: the start page, a campaign, a page such as the master data, or the station of a guide.
It follows while it is open: another window, another station, and it shows that one's help. A
guide's help offers its measuring card. The texts come from `data/help.yaml`."""

from __future__ import annotations

from functools import cache
from html import escape
from importlib import resources

import yaml
from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QApplication, QTextBrowser, QVBoxLayout, QWidget

from ..l10n import tr
from .measuring_cards_overlay import MeasuringCardsOverlay

WIDTH, FOLLOW_MS = 300, 400
KEY_NAMES = {"Ctrl", "Del", "Ins", "Home"}  # keys printed otherwise in other languages
PAGES = {"MeasurementsPage": "measurements", "MasterDataPage": "master_data",
         "ReportsPage": "reports", "TemplatesPage": "templates", "PlanEditorPage": "plan_editor",
         "KindsPage": "kinds", "ChoiceListsPage": "choice_lists"}


@cache
def help_data() -> dict:
    path = resources.files("okeydocu") / "data" / "help.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def help_texts() -> set[str]:
    """Every text of the help that is told in a language."""
    found = set()
    for topic in help_data().get("topics", {}).values():
        found |= {topic.get("here", "")} | set(topic.get("do", ()))
        found |= {what for _keys, what in topic.get("keys", ())}
    found |= {what for _keys, what in help_data().get("always", ())}
    return (found | KEY_NAMES) - {""}


def key_text(keys: str) -> str:
    """Keys as the keyboard of the language prints them, such as Strg+N."""
    return "+".join(tr(part) if part in KEY_NAMES else part for part in keys.split("+"))


def place_of(window) -> tuple[str, str | None]:
    """The topic of a window, and the function of the guide it runs, if any."""
    guide = getattr(window, "guide", None)
    if guide is not None and getattr(window, "kind", None):
        return f"guide.{window.kind}", guide.function
    page = getattr(window, "page", None)
    if page is not None and type(page).__name__ in PAGES:
        return PAGES[type(page).__name__], None
    campaign = getattr(window, "campaign", None)
    if campaign is not None:
        return ("campaign" if getattr(campaign, "campaign_id", None) else "home"), None
    return "home", None


def help_html(topic: str, function: str | None = None) -> str:
    data = help_data()
    entry = data.get("topics", {}).get(topic, {})
    here = tr(entry.get("here", "")).rstrip(".")
    html = f"<h3 style='margin:0 0 4px 0'>{escape(here)}</h3>"
    points = "".join(f"<li>{escape(tr(text))}</li>" for text in entry.get("do", ()))
    html += f"<ul style='margin-left:-20px'>{points}</ul>" if points else ""
    if function:
        html += f"<p><a href='card:{escape(function)}'>{escape(tr('Measuring card'))}</a></p>"
    keys = [*entry.get("keys", ()), *data.get("always", ())]
    rows = "".join(f"<tr><td style='padding-right:10px'><b>{escape(key_text(key))}</b></td>"
                   f"<td>{escape(tr(what))}</td></tr>" for key, what in keys)
    head = f"<p style='margin-bottom:2px'><b>{escape(tr('Keys'))}</b></p>"
    return f"{html}{head}<table>{rows}</table>"


class ContextHelp(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent, Qt.WindowType.Tool)
        self.setWindowTitle(tr("Help"))
        self.setFixedWidth(WIDTH)
        self.text = QTextBrowser()
        self.text.setOpenLinks(False)
        self.text.anchorClicked.connect(lambda url: self._open_card(url.toString()))
        column = QVBoxLayout(self)
        column.setContentsMargins(6, 6, 6, 6)
        column.addWidget(self.text)
        self.window_shown, self.place = None, None
        self.timer = QTimer(self)
        self.timer.setInterval(FOLLOW_MS)
        self.timer.timeout.connect(self._follow)

    def toggle(self) -> None:
        if self.isVisible():
            self.hide()
            self.timer.stop()
            return
        self.window_shown, self.place = None, None
        self._follow()
        self.show()
        self.timer.start()

    def _follow(self) -> None:
        """The active window, other than this one, and where it stands."""
        window = QApplication.activeWindow()
        if window is None or window is self:
            window = self.window_shown
        if window is None:
            return
        place = place_of(window)
        if window is not self.window_shown:
            self.window_shown = window
            frame = window.frameGeometry()
            self.resize(WIDTH, max(window.height() // 2, 360))
            room = window.screen().availableGeometry().right() if window.screen() else 1 << 30
            beside = frame.right() + 4 + WIDTH <= room  # else inside its right edge
            self.move(frame.right() + 4 if beside else frame.right() - WIDTH - 8, frame.top())
        if place != self.place:
            self.place = place
            self.text.setHtml(help_html(*place))

    def _open_card(self, link: str) -> None:
        if link.startswith("card:") and self.window_shown is not None:
            MeasuringCardsOverlay(self.window_shown, link[5:]).exec()
