# OkeyDocu - okeydocu/campaign/above.py
# The elements from one element up to the installation, each with what it states.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""What an element leaves open is often stated by one above it. The walk ends at the top of
the tree, at an element that is gone, or where the tree would turn back on itself."""

from __future__ import annotations

from collections.abc import Iterator


def upwards(db, asset_id: int | None) -> Iterator[tuple]:
    """Each element from `asset_id` upwards, as its row and the features it states."""
    seen = set()
    while asset_id is not None and asset_id not in seen:
        seen.add(asset_id)
        row = db.asset(asset_id)
        if row is None:
            return
        yield row, db.asset_features(asset_id)
        asset_id = row["parent_id"]


def stated_by(features: dict, key: str) -> str:
    return str(features.get(key) or "").strip()


def title_of(row) -> str:
    """Identifier and name, as a guide names an element."""
    return " ".join(part for part in (row["identifier"], row["name"]) if part)
