# OkeyDocu - okeydocu/campaign/supply_cable.py
# The supply cable an element is reached through, where an element above states it.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A reading from the PE contact of the plug to any point of a machine runs over the supply
cable of the machine, so what the machine states of that cable holds for every element below
it. The cable is taken whole, from the nearest element that states a length or a cross-section:
length, cross-section and material of two elements are never mixed. An element that states a
length or a cross-section itself is reckoned with its own cable alone."""

from __future__ import annotations

from dataclasses import dataclass

from .conductor_limit import CROSS_SECTION, LENGTH, MATERIAL

CABLE = (LENGTH, CROSS_SECTION, MATERIAL)
NAMING = (LENGTH, CROSS_SECTION)  # an element states a cable once it states one of these


@dataclass(frozen=True)
class CableAbove:
    owner: str  # identifier and name of the element that states the cable
    features: dict[str, str]


def states_cable(features: dict) -> bool:
    return any(str(features.get(key) or "").strip() for key in NAMING)


def cable_above(db, asset_id: int | None) -> CableAbove | None:
    """The cable of the nearest element at or above `asset_id` that states one."""
    seen = set()
    while asset_id is not None and asset_id not in seen:
        seen.add(asset_id)
        row = db.asset(asset_id)
        if row is None:
            return None
        features = db.asset_features(asset_id)
        if states_cable(features):
            owner = " ".join(part for part in (row["identifier"], row["name"]) if part)
            stated = {key: str(features.get(key) or "").strip() for key in CABLE}
            return CableAbove(owner, {key: value for key, value in stated.items() if value})
        asset_id = row["parent_id"]
    return None
