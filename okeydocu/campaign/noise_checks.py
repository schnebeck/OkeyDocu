# OkeyDocu - okeydocu/campaign/noise_checks.py
# What the noise emission area of a campaign still lacks, and where it departs from the norms.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Every series of noise measurements is framed by two calibration checks, the sound level
meter reading the level of a calibrator before and after. The readings of two checks in a row
may differ by 0.5 dB at most, or the series between them is void (EN ISO 11202, 4.2; EN ISO
3746, 5.2; EN ISO 3744, 5.2). The norms ask for a calibrator of class 1 to IEC 60942; one of a
lower class is said as a departure, which the report names, not as a block."""

from __future__ import annotations

import json

from ..devices import driver_info
from ..l10n import tr, value_text
from ..model import OPERATING_STATE
from .power_eval import power_results
from .workplace_eval import workplace_results

CHECK = "spl_check"  # the measuring function of a calibration check
LEVEL = "l_cal"  # the level read with the calibrator on the microphone
MOST_DRIFT_DB = 0.5
CALIBRATOR_CLASS = 1  # the class the norms ask of the calibrator
POWER_DECLARED_ABOVE = 80.0  # dB(A) at a workplace, from which LWA is declared


def check_levels(service, campaign_id: int) -> list[float]:
    """The level of each calibration check, in the order they were taken."""
    levels = []
    for row in service.measurements(campaign_id):
        if row["function"] != CHECK:
            continue
        found = next((value["base_value"] for value in service.values(row["id"])
                      if value["key"] == LEVEL and value["base_value"] is not None), None)
        if found is not None:
            levels.append(found)
    return levels


def operating_states(service, campaign_id: int) -> list[str]:
    """The operating states readings of the campaign were taken in, first typed first."""
    found: list[str] = []
    for row in service.measurements(campaign_id):
        for parameter in json.loads(row["parameters_json"]):
            if parameter.get("key") == OPERATING_STATE and parameter["value"] not in found:
                found.append(parameter["value"])
    return found


def noise_blockers(service, campaign_id: int) -> list[str]:
    site = service.campaign_site(campaign_id)
    found = [] if site and site["check"] else [
        tr("Noise emission: measuring site missing") if not site
        else tr("Noise emission: measuring site not qualified")]
    return found + _workplace_blockers(service, campaign_id) + \
        _power_blockers(service, campaign_id) + _check_blockers(service, campaign_id)


def power_wanted(service, campaign_id: int) -> bool:
    """Whether the declaration needs LWA: a workplace above 80 dB(A) (annex III, 1.7.4.2)."""
    return any(found.result is not None and found.result > POWER_DECLARED_ABOVE
               for found in workplace_results(service, campaign_id))


def _power_blockers(service, campaign_id: int) -> list[str]:
    found = []
    results = power_results(service, campaign_id)
    if not results and power_wanted(service, campaign_id):
        found.append(tr("Noise emission: LpA above 80 dB(A), the sound power LWA is missing"))
    for result in results:
        name = service.db.asset(result.machine)["name"]
        stated = service.db.asset_features(result.machine)
        if not all(stated.get(key) for key in ("box_l1", "box_l2", "box_l3")):
            found.append(tr("Noise emission: reference box missing at {place}", place=name))
        if not result.background:
            found.append(tr("Noise emission: background noise on the surface missing at"
                            " {place}", place=name))
        if result.missing:
            found.append(tr("Noise emission: positions missing at {place}", place=name))
    return list(dict.fromkeys(found))


def _workplace_blockers(service, campaign_id: int) -> list[str]:
    results = workplace_results(service, campaign_id)
    if not results:
        return [tr("Noise emission: no level measured at a workplace")]
    found = []
    for result in results:
        name = service.db.asset(result.place)["name"]
        if not result.background:
            found.append(tr("Noise emission: background noise missing at {place}", place=name))
        if result.distances is None:
            found.append(tr("Noise emission: distances to the main source missing at {place}",
                            place=name))
    return list(dict.fromkeys(found))


def _check_blockers(service, campaign_id: int) -> list[str]:
    levels = check_levels(service, campaign_id)
    if len(levels) < 2:
        return [tr("Noise emission: calibration check after the series missing")
                if levels else tr("Noise emission: calibration check missing")]
    return [tr("Noise emission: calibration drifted by {drift} dB, the series is void",
               drift=value_text(f"{abs(after - before):.1f}"))
            for before, after in zip(levels, levels[1:])
            if abs(after - before) > MOST_DRIFT_DB + 1e-9]


def noise_departures(service, campaign_id: int) -> list[str]:
    """What the norms ask otherwise, without blocking the closing."""
    found = []
    for booked in service.instruments(campaign_id):
        info = driver_info(booked.driver)
        if info is not None and info.calibrator and info.accuracy_class > CALIBRATOR_CLASS:
            found.append(tr("Calibrator of class {found}: the norms ask for class 1",
                            found=info.accuracy_class))
    return found
