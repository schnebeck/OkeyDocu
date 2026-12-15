# OkeyDocu - okeydocu/devices/profitest_prime/value_entry.py
# A value typed into the entry field open on the PROFITEST PRIME, as a scanner types it.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The instrument takes text from a barcode scanner, and `USERINPUT` puts text into the same
buffer. It reads the buffer once typing has paused for 200 ms. With its on-screen keyboard
open, plain text goes into the field at the cursor; framed by stars it is a command of the
scanner's own. `*DEL*ALL*` empties the field and `*OK*` confirms it as the keyboard's Enter
does, which closes the keyboard and takes the value over.

Three lines leave here and nothing else: empty, the value, confirm. The value holds only what
the keyboard itself offers, digits, point and slash: the instrument does not check what the
scanner types, so a comma would stand in the field as a character. Other star commands are
never sent. One of them sets the current database object without a check, and a search from
there runs in a circle that stops the instrument until its power is cut.

The operator opens the field on the instrument first. With no keyboard open, plain text would
start a database search, and `*OK*` would confirm whatever list or question is shown."""

from __future__ import annotations

import re

from ...l10n import tr
from ..base import DeviceError

COMMAND = "USERINPUT"
CLEAR = f"{COMMAND} *DEL*ALL*"
CONFIRM = f"{COMMAND} *OK*"
GAP_S = 0.6  # longer than the pause after which the instrument reads its buffer
KEYBOARD = re.compile(r"[0-9./]{1,26}")


def keyboard_text(value: str) -> str:
    """`value` as the instrument's keyboard writes it: the decimal comma as a point."""
    text = "".join(value.split()).replace(",", ".")
    if not KEYBOARD.fullmatch(text):
        raise DeviceError(tr("The instrument's keyboard cannot type {value}.", value=repr(value)))
    return text


def entry_lines(value: str) -> tuple[str, str, str]:
    return CLEAR, f"{COMMAND} {keyboard_text(value)}", CONFIRM


def allowed(line: str) -> bool:
    """Whether `line` is one of the three lines of a value entry."""
    if line in (CLEAR, CONFIRM):
        return True
    command, _, text = line.partition(" ")
    return command == COMMAND and KEYBOARD.fullmatch(text) is not None
