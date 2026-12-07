# OkeyDocu - tests/test_status_segments.py
# The segments of the status bar and the state of the instrument said in them.
# l10n: de
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A state is said in a few words, whose state first; the sentence behind it waits in the
tool tip. Only a state to act on carries a mark, and a rule parts two segments on show."""

import pytest

from okeydocu.l10n import speaking
from okeydocu.ui.instrument_state import (
    BY_EYE,
    BY_HAND,
    CONNECTED,
    CONNECTING,
    ELSEWHERE,
    LOST,
    PAUSED,
    InstrumentState,
)
from okeydocu.ui.status_segments import Segments, StateLabel


@pytest.fixture(autouse=True)
def german():
    with speaking("de"):
        yield


@pytest.mark.parametrize("kind, said", [
    (CONNECTED, "Meter 1: verbunden"),
    (LOST, "Meter 1: nicht verbunden"),
    (CONNECTING, "Meter 1: verbindet …"),
    (PAUSED, "Meter 1: unterbrochen"),
    (BY_EYE, "Meter 1: abgelesen"),
])
def test_the_instrument_is_named_before_its_state(kind, said):
    assert InstrumentState(kind, "Meter 1").text == said


def test_a_campaign_without_an_instrument_says_so_in_two_words():
    assert InstrumentState(BY_HAND).text == "Ohne Messgerät"


def test_an_instrument_measuring_elsewhere_names_the_campaign():
    state = InstrumentState(ELSEWHERE, "Meter 1", "Halle 2")
    assert state.text == "Meter 1: misst für „Halle 2“"
    assert "holt das Messgerät" in state.explanation


def test_only_the_connection_carries_a_mark():
    marked = {kind for kind in (CONNECTED, LOST, CONNECTING, PAUSED, ELSEWHERE, BY_EYE, BY_HAND)
              if InstrumentState(kind).mark}
    assert marked == {CONNECTED, LOST}
    assert InstrumentState(CONNECTED).mark != InstrumentState(LOST).mark


def test_what_the_connection_reports_leads_the_explanation():
    state = InstrumentState(LOST, "Meter 1", detail="Meter 1 wurde getrennt")
    first, second = state.explanation.split("\n")
    assert first == "Meter 1 wurde getrennt" and "Speichermanager" in second


def test_a_label_says_the_words_and_keeps_the_sentence_under_the_mouse(qtbot):
    label = StateLabel()
    qtbot.addWidget(label)
    assert label.isHidden()
    label.show_instrument(InstrumentState(LOST, "Meter 1"))
    assert not label.isHidden()
    assert label.said == "Meter 1: nicht verbunden"
    assert InstrumentState(LOST).mark in label.text()
    assert "Speichermanager" in label.toolTip()
    label.show_instrument(None)
    assert label.isHidden() and label.said == ""


def test_notes_stand_behind_a_triangle_each(qtbot):
    label = StateLabel(gives_way=True)
    qtbot.addWidget(label)
    label.show_notes(["Calibrator of class 2", "Wind above 5 m/s"])
    assert label.text().count("▲") == 2
    assert label.said == "Calibrator of class 2\nWind above 5 m/s"
    label.show_notes([])
    assert label.isHidden()


def test_a_note_is_shown_as_typed_not_as_markup(qtbot):
    label = StateLabel()
    qtbot.addWidget(label)
    label.show_notes(["L < 3 dB"])
    assert "L &lt; 3 dB" in label.text()


def test_a_rule_parts_only_segments_on_show(qtbot):
    segments = Segments()
    qtbot.addWidget(segments)
    labels = [StateLabel() for _ in range(3)]
    for label in labels:
        segments.add(label)
    segments.show()
    labels[1].say("second")
    labels[2].say("third")
    assert segments.shown() == labels[1:]
    rules = [rule for rule, _ in segments.pairs]
    assert [not rule.isHidden() for rule in rules] == [False, False, True]
    labels[0].say("first")
    assert [not rule.isHidden() for rule in rules] == [False, True, True]
