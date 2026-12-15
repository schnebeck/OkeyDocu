# OkeyDocu - okeydocu/ui/typed_value.py
# A value for the entry field of a setting, asked for before it is sent to the instrument.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A setting whose list ends in a value entered by hand words that value as the instrument
does, such as "<9,99" with its unit: a sign, a number with a decimal comma, a unit. The
number is asked for, and what is taken over reads the same way with the new number in its
place."""

from __future__ import annotations

import re
from dataclasses import replace

from PySide6.QtWidgets import QInputDialog

from ..devices.screen import Setting
from ..l10n import N_, tr

_WORDED = re.compile(r"([<>]?)\s*(\d+(?:[.,]\d+)?)\s*(.*)")
_NUMBER = re.compile(r"\d+(?:[.,]\d+)?")
ASK = N_("Open the entry with the pen on the instrument, then send.\n{name} {sign} \u2026 {unit}:")


def parts(typed: str) -> tuple[str, str, str]:
    """Sign, number and unit of a value as a list words it."""
    match = _WORDED.fullmatch(typed.strip())
    return (match[1], match[2], match[3]) if match else ("", "", typed)


def name_of(setting: Setting) -> str:
    """What the setting is called, as its row names it before the value."""
    shown = setting.shown
    cut = min((shown.find(sign) for sign in "<>" if sign in shown), default=len(shown))
    return shown[:cut].strip(" :")


def worded(setting: Setting, number: str) -> str:
    """The setting's value entered by hand with `number` in it, as the list then reads."""
    sign, _, unit = parts(setting.typed)
    choice = f"{sign}{number.replace('.', ',')}{unit}"
    return replace(setting, typed=choice).worded(choice)


def ask(parent, setting: Setting) -> str | None:
    """The number to send, or None where the question was cancelled."""
    sign, number, unit = parts(setting.typed)
    question = tr(ASK, name=name_of(setting), sign=sign, unit=unit)
    text, ok = QInputDialog.getText(parent, tr("Send a value"), question, text=number)
    text = "".join(text.split())
    return text if ok and _NUMBER.fullmatch(text) else None
