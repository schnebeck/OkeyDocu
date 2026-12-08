# OkeyDocu - tests/test_about_card.py
# l10n: de
# The card behind "Help, About": the program by name and the two notices before measuring.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QLabel

from okeydocu import APP_NAME, __version__
from okeydocu.ui.about_card import AboutCard


def test_the_card_says_who_may_measure_and_what_is_not_answered_for(window):
    card = AboutCard(window)
    assert f"{APP_NAME} {__version__}" in [label.text() for label in card.findChildren(QLabel)]
    assert "Lebensgefahr" in card.danger.text()
    assert "nur Elektrofachkräfte" in card.danger.text()
    assert "Keine Gewähr" in card.no_warranty.text()
    assert "soweit das Gesetz es zulässt" in card.no_warranty.text()
    assert "{name}" not in card.danger.text() + card.no_warranty.text()
    assert card.cancel_button.isHidden()
    assert card.ok_button.text() == "Schließen"


def test_the_help_menu_opens_the_card_and_closing_gives_the_window_back(window, qtbot):
    seen = []

    def look_and_close():
        card = window.findChild(AboutCard)
        seen.append(card.isVisible())
        card.ok_button.click()

    QTimer.singleShot(0, look_and_close)
    window.about_action.trigger()
    assert seen == [True]
    assert window.campaign.isEnabled()
