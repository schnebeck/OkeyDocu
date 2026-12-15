# OkeyDocu - okeydocu/serials/match.py
# Compares the serial numbers of a list with those noted on the elements of an installation.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A line of the list belongs to the element whose reference designation it names: the same
one, or the end of a longer one, so -10A1 finds =M1+S1-10A1. Each element then says how its
number stands against the list; a line no element takes stands for a part the tree lacks,
and a number two parts carry is marked, wherever they are."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from .sheet import Entry

SAME, NEW, DIFFERS, NOT_LISTED, NOT_IN_TREE = "same", "new", "differs", "not_listed", "not_in_tree"


@dataclass
class Match:
    asset_id: int | None  # none for a line no element takes
    designation: str
    noted: str  # the number noted on the element
    listed: str  # the number of the list
    state: str
    twice: bool = False  # the number is carried by another part too


def _plain(text: str) -> str:
    return "".join(text.split()).casefold()


def _owner(designation: str, elements: list[tuple[int, str]]) -> int | None:
    """The element a designation names: the same one first, else the one it ends."""
    wanted = _plain(designation)
    if not wanted:
        return None
    exact = [asset for asset, mark in elements if _plain(mark) == wanted]
    if exact:
        return exact[0]
    ending = [asset for asset, mark in elements if mark and _plain(mark).endswith(wanted)]
    return ending[0] if len(ending) == 1 else None


def compare(elements: list[tuple[int, str, str]], listed: list[Entry]) -> list[Match]:
    """`elements` are id, designation and noted number of the parts to check, in the order
    they are shown; the matches follow it, the lines no element takes come last."""
    marks = [(asset, mark) for asset, mark, _ in elements]
    taken: dict[int, Entry] = {}
    loose = []
    for entry in listed:
        owner = _owner(entry.designation, marks)
        if owner is None or owner in taken:
            loose.append(entry)
        else:
            taken[owner] = entry
    found = []
    for asset, mark, noted in elements:
        entry = taken.get(asset)
        if entry is None:
            found.append(Match(asset, mark, noted, "", NOT_LISTED))
            continue
        state = NEW if not noted else SAME if _plain(noted) == _plain(entry.serial) else DIFFERS
        found.append(Match(asset, mark, noted, entry.serial, state))
    found += [Match(None, entry.designation, "", entry.serial, NOT_IN_TREE) for entry in loose]

    def numbers(match: Match) -> set[str]:
        return {_plain(number) for number in (match.noted, match.listed) if number}

    counted = Counter(number for match in found for number in numbers(match))
    for match in found:
        match.twice = any(counted[number] > 1 for number in numbers(match))
    return found
