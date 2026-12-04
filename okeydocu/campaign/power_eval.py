# OkeyDocu - okeydocu/campaign/power_eval.py
# The sound power of a machine from the levels on its measurement surface, after EN ISO 3746.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Readings with the machine running are grouped by operating state, each position's last one
counting; the background noise by position. A position stands for its share of its face, so
the mean over the surface weighs each level with that share (8.2): Lp = 10 lg((1/S) sum
Si 10^(0.1 Lpi)). From the difference dL to the background follows K1: none above 10 dB, 3 dB
below 3 dB with the result an upper bound (4.2). K2 = 10 lg(1 + 4 S/A) from the site's
absorption area (annex A), at most 7 dB for this standard (4.3). LWA = Lp - K1 - K2 +
10 lg(S/1 m^2). The standard asks for more positions where the levels spread over more
decibels than twice their number (8.2.2). Grade 3: sigma_R0 = 3 dB, U = 1.6 sigma_tot, the
machine taken as steady with sigma_omc 0.5 dB."""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field

from ..model import OPERATING_STATE, POSITION
from .acoustics import k2
from .power_surface import Surface, surface_of

POWER, POWER_BACKGROUND = "spl_power", "spl_power_background"
LEVEL = "l_aeq"
MOST_K2_DB = 7.0
SIGMA = math.sqrt(3.0 ** 2 + 0.5 ** 2)
COVERAGE = 1.6


def k1_survey(difference: float) -> float:
    if difference > 10:
        return 0.0
    if difference < 3:
        return 3.0
    return -10 * math.log10(1 - 10 ** (-0.1 * difference))


def surface_mean(levels: dict[int, float], shares: dict[int, float]) -> float:
    total = sum(shares[number] for number in levels)
    return 10 * math.log10(sum(shares[number] * 10 ** (0.1 * level)
                               for number, level in levels.items()) / total)


def shares_of(surface: Surface) -> dict[int, float]:
    """The part of the surface each position stands for, in square metres."""
    counts: dict[str, int] = {}
    for found in surface.positions():
        counts[found.face] = counts.get(found.face, 0) + 1
    faces = surface.faces()
    return {found.number: faces[found.face][0] * faces[found.face][1] / counts[found.face]
            for found in surface.positions()}


@dataclass
class PowerResult:
    machine: int
    state: str
    surface: Surface
    levels: dict[int, float]
    background: dict[int, float]
    absorption: float | None
    notes: list[str] = field(default_factory=list)

    @property
    def shares(self) -> dict[int, float]:
        return shares_of(self.surface)

    @property
    def missing(self) -> list[int]:
        return [number for number in self.shares if number not in self.levels]

    @property
    def level(self) -> float:
        return surface_mean(self.levels, self.shares)

    @property
    def difference(self) -> float | None:
        if not self.background:
            return None
        return self.level - surface_mean(self.background, self.shares)

    @property
    def k1(self) -> float | None:
        return None if self.difference is None else k1_survey(self.difference)

    @property
    def k2(self) -> float | None:
        return None if self.absorption is None else k2(self.surface.area, self.absorption)

    @property
    def power(self) -> float | None:
        if self.k1 is None or self.k2 is None:
            return None
        return self.level - self.k1 - self.k2 + 10 * math.log10(self.surface.area)

    @property
    def valid(self) -> bool:
        return self.k2 is not None and self.k2 <= MOST_K2_DB and not self.missing

    @property
    def spread_too_wide(self) -> bool:
        values = list(self.levels.values())
        return len(values) > 1 and max(values) - min(values) > 2 * len(self.shares)

    @property
    def uncertainty(self) -> float:
        return COVERAGE * SIGMA


def power_results(service, campaign_id: int) -> list[PowerResult]:
    groups: dict[tuple[int, str], PowerResult] = {}
    background: dict[int, dict[int, float]] = {}
    absorption = service.site_absorption(campaign_id)
    for row in service.measurements(campaign_id):
        if row["function"] not in (POWER, POWER_BACKGROUND) or row["asset_id"] is None:
            continue
        parameters = {item["key"]: item["value"] for item in json.loads(row["parameters_json"])}
        level = next((value["base_value"] for value in service.values(row["id"])
                      if value["key"] == LEVEL), None)
        if level is None or not str(parameters.get(POSITION, "")).isdigit():
            continue
        number = int(parameters[POSITION])
        if row["function"] == POWER_BACKGROUND:
            background.setdefault(row["asset_id"], {})[number] = level
            continue
        key = (row["asset_id"], parameters.get(OPERATING_STATE, ""))
        if key not in groups:
            features = service.db.asset_features(row["asset_id"])
            groups[key] = PowerResult(row["asset_id"], key[1],
                                      surface_of(lambda name: features.get(name, "")), {}, {},
                                      absorption)
        groups[key].levels[number] = level
    for result in groups.values():
        result.background = background.get(result.machine, {})
    return list(groups.values())
