# OkeyDocu - okeydocu/store/supply.py
# Kinds of elements a later version brings, added once to a database an earlier one made.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A database starts with the kinds and choice lists of the version that made it. A kind a
later version brings carries `since` in `data/kinds.yaml`; the first start of that version
adds it, with the choice lists its features name where the database lacks them. The keys
added are noted by the caller, so a kind deleted afterwards stays deleted: it is offered once.
Kinds without `since` are those of the first release and are never added again."""

from __future__ import annotations

from functools import cache
from importlib import resources

import yaml

from .choice_lists import shipped_choice_lists
from .kinds import shipped_kinds


@cache
def later_kinds() -> frozenset[str]:
    """The keys of the shipped kinds a version after the first release brought."""
    raw = yaml.safe_load(
        (resources.files("okeydocu") / "data" / "kinds.yaml").read_text(encoding="utf-8"))
    return frozenset(item["key"] for item in raw["kinds"] if item.get("since"))


def supply_kinds(db, noted: set[str]) -> list[str]:
    """Adds the later kinds the database lacks and that were never offered to it, and returns
    the keys added. Kinds keep the order they are shipped in, behind those there are."""
    have = {row["key"] for row in db.query("SELECT key FROM asset_kinds")}
    lists = {row["key"] for row in db.query("SELECT key FROM choice_lists")}
    shipped_lists = {chosen.key: chosen for chosen in shipped_choice_lists()}
    added = []
    for kind in shipped_kinds():
        if kind.key not in later_kinds() or kind.key in have or kind.key in noted:
            continue
        for feature in kind.features:
            wanted = feature.choice_list
            if wanted and wanted not in lists and wanted in shipped_lists:
                db.save_choice_list(shipped_lists[wanted])
                lists.add(wanted)
        db.save_kind(kind)
        added.append(kind.key)
    return added
