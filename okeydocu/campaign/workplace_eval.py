# OkeyDocu - okeydocu/campaign/workplace_eval.py
# The emission sound pressure level at each workplace and operating state, after EN ISO 11202.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Readings with the machine running are grouped by workplace and operating state, the
background noise by workplace. Repetitions are averaged energetically (11202, 11.2.2 and the
example of EN ISO 11200, B.3). From the difference dL to the background follows K1 =
-10 lg(1 - 10^(-0.1 dL)): none above 15 dB, 3 dB below 3 dB, the result then an upper bound
(6.4). K3 follows from the workplace's distances to the main source and the site's absorption
area (annex A.1). LpA = L'pA - K1 - K3; LpCpeak is the highest peak, uncorrected (8).

Grade 2 asks for a meter of class 1, dL of at least 6 dB and K3 at d_max of at most 4 dB
(4.1, 6.4, A.1.3); otherwise grade 3, with dL of at least 3 dB. The uncertainty is
U = 1.6 sigma_tot, sigma_tot = sqrt(sigma_R0^2 + sigma_omc^2), sigma_R0 1.5 dB in grade 2 and
3 dB in grade 3, sigma_omc the spread of the repetitions (12); with a single reading it is taken
as 0.5 dB, the value for a steady machine, and said so."""

from __future__ import annotations

import json
import math
import statistics
from dataclasses import dataclass, field

from ..devices import driver_info
from ..model import OPERATING_STATE
from .acoustics import k2, k3

BACKGROUND, WORKPLACE = "spl_background", "spl_workplace"
LEVEL, PEAK = "l_aeq", "l_cpeak"
SIGMA_R0 = {2: 1.5, 3: 3.0}
STEADY_SIGMA_OMC = 0.5
COVERAGE = 1.6  # one-sided, for comparing with a limit


def energetic_mean(levels: list[float]) -> float:
    return 10 * math.log10(sum(10 ** (0.1 * level) for level in levels) / len(levels))


def k1(difference: float) -> float:
    if difference > 15:
        return 0.0
    if difference < 3:
        return 3.0
    return -10 * math.log10(1 - 10 ** (-0.1 * difference))


@dataclass
class WorkplaceResult:
    place: int
    state: str
    machine: list[float]
    background: list[float]
    peaks: list[float]
    meter_class: int
    absorption: float | None
    distances: tuple[float, float] | None
    notes: list[str] = field(default_factory=list)

    @property
    def level(self) -> float:
        return energetic_mean(self.machine)

    @property
    def background_level(self) -> float | None:
        return energetic_mean(self.background) if self.background else None

    @property
    def difference(self) -> float | None:
        noise = self.background_level
        return None if noise is None else self.level - noise

    @property
    def k1(self) -> float | None:
        return None if self.difference is None else k1(self.difference)

    @property
    def k3(self) -> float | None:
        if self.absorption is None or self.distances is None:
            return None
        return k3(*self.distances, self.absorption)

    @property
    def k3_far(self) -> float | None:
        if self.absorption is None or self.distances is None:
            return None
        return min(7.0, k2(2 * math.pi * max(0.5, self.distances[1]) ** 2, self.absorption))

    @property
    def result(self) -> float | None:
        if self.k1 is None or self.k3 is None:
            return None
        return self.level - self.k1 - self.k3

    @property
    def peak(self) -> float | None:
        return max(self.peaks) if self.peaks else None

    @property
    def grade(self) -> int | None:
        """2 or 3, None where even grade 3 is missed."""
        difference = self.difference
        if difference is None or difference < 3:
            return None
        if self.meter_class == 1 and difference >= 6 and (self.k3_far or 99) <= 4:
            return 2
        return 3

    @property
    def sigma_omc(self) -> float:
        return statistics.stdev(self.machine) if len(self.machine) > 1 else STEADY_SIGMA_OMC

    @property
    def uncertainty(self) -> float | None:
        grade = self.grade
        if grade is None:
            return None
        return COVERAGE * math.sqrt(SIGMA_R0[grade] ** 2 + self.sigma_omc ** 2)


def _number(text: str) -> float | None:
    try:
        return float(str(text).replace(",", ".").split()[0])
    except (ValueError, IndexError):
        return None


def workplace_results(service, campaign_id: int) -> list[WorkplaceResult]:
    """One result per workplace and operating state, in the order first measured."""
    groups: dict[tuple[int, str], WorkplaceResult] = {}
    background: dict[int, list[float]] = {}
    absorption = service.site_absorption(campaign_id)
    for row in service.measurements(campaign_id):
        if row["function"] not in (BACKGROUND, WORKPLACE) or row["asset_id"] is None:
            continue
        values = {value["key"]: value["base_value"] for value in service.values(row["id"])}
        if values.get(LEVEL) is None:
            continue
        if row["function"] == BACKGROUND:
            background.setdefault(row["asset_id"], []).append(values[LEVEL])
            continue
        state = next((parameter["value"] for parameter in json.loads(row["parameters_json"])
                      if parameter.get("key") == OPERATING_STATE), "")
        key = (row["asset_id"], state)
        if key not in groups:
            features = service.db.asset_features(row["asset_id"])
            near, far = _number(features.get("source_near", "")), \
                _number(features.get("source_far", ""))
            info = driver_info(row["source"].removeprefix("device:"))
            groups[key] = WorkplaceResult(
                row["asset_id"], state, [], [], [],
                info.accuracy_class if info and info.accuracy_class else 1, absorption,
                (near, far) if near is not None and far is not None else None)
        groups[key].machine.append(values[LEVEL])
        if values.get(PEAK) is not None:
            groups[key].peaks.append(values[PEAK])
    for result in groups.values():
        result.background = background.get(result.place, [])
    return list(groups.values())
