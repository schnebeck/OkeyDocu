# OkeyDocu - okeydocu/campaign/winding_limits.py
# Minimum values for the winding insulation of rotating machines, after IEC 60034-27-4.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""IEC 60034-27-4 (VDE 0530-27-4):2019 recommends minimum values for the winding insulation of
rotating machines. Table 3: the insulation resistance after 1 minute, corrected to 40 C,
5 MOhm for low-voltage windings and 100 MOhm for high-voltage windings on synthetic resin.
Table 4: the polarization index 2.0 for high-voltage windings on synthetic resin; for
low-voltage machines the standard recommends none (8.3). Shellac and asphalt systems
(1.5, rated kV + 1 MOhm) are not proposed, as an element does not state its insulation system.
The dielectric absorption ratio has no agreed criterion (E.2)."""

from __future__ import annotations

import re

MACHINES = ("electric_engine", "generator")  # kinds with a winding the standard covers
RATED_VOLTAGE = "rated_voltage"
HIGH_VOLTAGE = 1000.0  # V: from here on, high-voltage insulation systems
OHM = "\u03a9"


def rated_volts(stated: str) -> float | None:
    found = re.search(r"\d+(?:[.,]\d+)?", stated or "")
    return float(found[0].replace(",", ".")) if found else None


def winding_limits(kind: str, stated) -> dict[str, str]:
    """Limits proposed by result key for a machine's winding; nothing for another element.
    `stated` answers what the element states for a feature key."""
    if kind not in MACHINES:
        return {}
    volts = rated_volts(stated(RATED_VOLTAGE))
    if volts is not None and volts >= HIGH_VOLTAGE:
        return {"riso": "100M" + OHM, "pi": "2"}
    return {"riso": "5M" + OHM}  # low voltage, or not stated: the lower requirement
