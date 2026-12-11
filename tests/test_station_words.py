# OkeyDocu - tests/test_station_words.py
# The words of a station scroll where the column is too low for them.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from okeydocu.ui.station_words import StationWords

LONG = "".join(f"<p>Paragraph {number} of a station with much to say.</p>" for number in range(40))


def shown(qtbot, text):
    words = StationWords()
    qtbot.addWidget(words)
    words.resize(300, 200)
    words.setText(text)
    words.show()
    qtbot.waitExposed(words)
    return words


def test_long_words_scroll_and_short_ones_do_not(qtbot):
    assert shown(qtbot, LONG).verticalScrollBar().maximum() > 0
    assert shown(qtbot, "<p>Short.</p>").verticalScrollBar().maximum() == 0


def test_the_words_never_scroll_sideways(qtbot):
    words = shown(qtbot, LONG)
    assert words.horizontalScrollBar().maximum() == 0
    assert words.label.width() <= words.viewport().width()


def test_text_and_links_pass_through(qtbot):
    words = shown(qtbot, "<a href='list'>Show list</a>")
    assert "Show list" in words.text()
    with qtbot.waitSignal(words.linkActivated) as followed:
        words.label.linkActivated.emit("list")
    assert followed.args == ["list"]


def test_a_station_begins_at_the_top(qtbot):
    words = shown(qtbot, LONG)
    words.verticalScrollBar().setValue(words.verticalScrollBar().maximum())
    words.to_top()
    assert words.verticalScrollBar().value() == 0
