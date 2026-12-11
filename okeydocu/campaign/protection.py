# OkeyDocu - okeydocu/campaign/protection.py
# The protective device in front of an element and the supply it stands in.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A fault at an element is disconnected by the protective device in front of it: the nearest
element at or above it that states the characteristic of an overcurrent device together with
a rated current. The device is taken whole from that one element. What an RCD states as its
own characteristic says how it delays and is none of these; the breaker part of an RCBO is.
Nominal voltage and earthing system are those of the nearest element at or above that states
them."""

from __future__ import annotations

from dataclasses import dataclass

from .above import stated_by, title_of, upwards
from .bonding_limit import RATED

OVERCURRENT = ("characteristic", "breaker_characteristic")  # the lists of such devices
VOLTAGES = ("nominal_voltage", "supply_voltage")
EARTHING = "earthing_system_type"


@dataclass(frozen=True)
class Protection:
    characteristic: str
    rated: str  # the rated current, as stated
    owner: str = ""  # the element that states the device, where it is not the measured one
    voltage: str = ""  # the nominal voltage, as stated
    earthing: str = ""


def _characteristic(db, kind: str, features: dict) -> str:
    """The characteristic of an overcurrent device an element of this kind states."""
    rows = db.query("SELECT key FROM kind_features WHERE kind=? AND choice_list IN (?, ?)"
                    " ORDER BY position", kind, *OVERCURRENT)
    return next((stated_by(features, row["key"]) for row in rows
                 if stated_by(features, row["key"])), "")


def protection_at(db, asset_id: int | None, place_id: int | None = None) -> Protection | None:
    """The device in front of `asset_id`; None where no element at or above states one.
    `place_id` is the element the probes are placed at, which is not named as the owner."""
    device, voltage, earthing = None, "", ""
    for row, features in upwards(db, asset_id):
        characteristic = _characteristic(db, row["kind"], features)
        if device is None and characteristic and stated_by(features, RATED):
            owner = "" if row["id"] in (asset_id, place_id) else title_of(row)
            device = (characteristic, stated_by(features, RATED), owner)
        voltage = voltage or next((stated_by(features, key) for key in VOLTAGES
                                   if stated_by(features, key)), "")
        earthing = earthing or stated_by(features, EARTHING)
    if device is None:
        return None
    return Protection(*device, voltage, earthing)
