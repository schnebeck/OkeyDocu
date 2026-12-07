# OkeyDocu - okeydocu/ui/instrument_state.py
# What the instrument of the campaign on screen is doing, in a word and in a sentence.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The status bar says in one word how the campaign gets its readings; the sentence that
explains the word waits in its tool tip. A state that needs attention carries a mark in the
colour of its kind, the others none."""

from __future__ import annotations

from dataclasses import dataclass

from ..l10n import N_, tr
from .status_badges import BAD, GOOD, WAITING

CONNECTED, LOST, CONNECTING = GOOD, BAD, WAITING
PAUSED, ELSEWHERE, BY_EYE, BY_HAND, IMPORTED = "paused", "elsewhere", "by_eye", "by_hand", "imported"
MARKS = {CONNECTED: "#27ae60", LOST: "#c0392b"}

WORDS = {
    CONNECTED: (N_("connected"),
                N_("Measure on the instrument and press the share key. Each value appears"
                   " here at once and is saved.")),
    LOST: (N_("not connected"),
           N_("Without a connection the instrument shows the memory manager instead of"
              " sharing. Save there or wait, the app connects by itself.")),
    CONNECTING: (N_("connecting …"), ""),
    PAUSED: (N_("paused"),
             N_("Resume measuring connects the instrument with this campaign.")),
    ELSEWHERE: (N_("measures for “{title}”"),
                N_("Resume measuring brings the instrument to this campaign.")),
    BY_EYE: (N_("read by eye"),
             N_("Measure with a guided measurement and type in what the display shows;"
                " readings can also be entered by hand.")),
    BY_HAND: (N_("Without an instrument"),
              N_("Enter readings by hand or add photos.")),
    IMPORTED: (N_("Imported"),
               N_("Check and revise the imported data. Ending the campaign seals the record,"
                  " only then is the report created.")),
}


@dataclass(frozen=True)
class InstrumentState:
    kind: str
    instrument: str = ""  # its name; a campaign without one has none
    title: str = ""  # of the campaign the instrument measures for instead
    detail: str = ""  # what the connection itself reports

    @property
    def word(self) -> str:
        return tr(WORDS[self.kind][0], title=self.title)

    @property
    def text(self) -> str:
        """As the status bar says it: the instrument, then its state."""
        return f"{self.instrument}: {self.word}" if self.instrument else self.word

    @property
    def explanation(self) -> str:
        told = [self.detail, tr(WORDS[self.kind][1]) if WORDS[self.kind][1] else ""]
        return "\n".join(part for part in told if part)

    @property
    def mark(self) -> str:
        """The colour of the mark, empty for a state that needs none."""
        return MARKS.get(self.kind, "")
