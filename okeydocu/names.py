# OkeyDocu - okeydocu/names.py
# Whose the names are that the program and its documents mention.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The names of instruments, makers and programs, each group with the companies or persons
they belong to. A group names the maker's brand and the products of that brand the program
mentions; where a brand is held by one company of a group and the instruments are made by
another, both are named. The About card and the READMEs show this list; a test keeps the
READMEs in step with it."""

from __future__ import annotations

OWNERS: tuple[tuple[str, str], ...] = (
    ("GOSSEN METRAWATT, PROFITEST, IZYTRONIQ", "GMC-Instruments GmbH, Gossen Metrawatt GmbH"),
    ("Brymen, BM877", "Brymen Technology Corporation"),
    ("PCE Instruments, PCE-428, PCE-SC 43", "PCE Instruments SE, PCE Deutschland GmbH"),
    ("Xiaomi, LYWSD03MMC", "Xiaomi Inc."),
    ("Tempest, WeatherFlow, WEATHERmeter", "WeatherFlow-Tempest, Inc."),
    ("Bluetooth", "Bluetooth SIG, Inc."),
    ("KDE, Plasma", "KDE e.V."),
    ("Qt, PySide", "The Qt Company Ltd."),
    ("Python", "Python Software Foundation"),
    ("Flatpak, Flathub", "GNOME Foundation, Inc."),
    ("GitHub", "GitHub, Inc."),
    ("Linux", "Linus Torvalds"),
)
