# OkeyDocu - okeydocu/campaign/noise_declaration.py
# The noise emission declaration of a machine: dual-number values and the sentences for its manual.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""EN ISO 4871, 5: the dual-number declaration states the measured value L and its
uncertainty K, each rounded to whole decibels, with the operating conditions and the standards
used, and names itself a "declared dual-number noise emission value in accordance with ISO
4871". K is the expanded uncertainty U of the measurement (1.6 sigma_tot, one-sided). The
Machinery Regulation (EU) 2023/1230, annex III, 1.7.4.2, says what the instructions carry:
LpA at the workplace where it exceeds 70 dB(A), else that it does not; LpCpeak where it
exceeds 63 Pa (130 dB(C)); LWA where LpA exceeds 80 dB(A)."""

from __future__ import annotations

import math

from ..l10n import tr
from .power_eval import power_results
from .workplace_eval import workplace_results

LIMIT_LEVEL, LIMIT_PEAK, LIMIT_POWER = 70.0, 130.0, 80.0


def whole(value: float) -> int:
    """Rounded to whole decibels, a half up."""
    return math.floor(value + 0.5)


def declared_rows(service, campaign_id: int) -> list[list[str]]:
    """Quantity, where and in what state, L, K, and what the declaration says."""
    rows = []
    for found in workplace_results(service, campaign_id):
        if found.result is None:
            continue
        place = service.db.asset(found.place)["name"]
        level, spread = whole(found.result), whole(found.uncertainty or 0)
        rows.append(["LpA", place, found.state, f"{level} dB(A)", f"{spread} dB",
                     f"{level} dB(A)" if found.result > LIMIT_LEVEL else "\u2264 70 dB(A)"])
        if found.peak is not None:
            rows.append(["LpCpeak", place, found.state, f"{whole(found.peak)} dB(C)", "",
                         f"{whole(found.peak)} dB(C)" if found.peak > LIMIT_PEAK
                         else "\u2264 130 dB(C)"])
    for found in power_results(service, campaign_id):
        if found.valid and found.power is not None:
            rows.append(["LWA", service.db.asset(found.machine)["name"], found.state,
                         f"{whole(found.power)} dB(A)", f"{whole(found.uncertainty)} dB",
                         f"{whole(found.power)} dB(A)"])
    return rows


def manual_sentences(service, campaign_id: int) -> list[str]:
    """What the instructions for use say about the noise, only what applies."""
    places = workplace_results(service, campaign_id)
    powers = [found for found in power_results(service, campaign_id) if found.valid]
    loudest = max((found.result for found in places if found.result is not None), default=None)
    peak = max((found.peak for found in places if found.peak is not None), default=None)
    found = []
    if loudest is not None:
        found.append(tr("The A-weighted emission sound pressure level at the workplace is"
                        " LpA = {level} dB(A), uncertainty K = {spread} dB.",
                        level=whole(loudest), spread=_spread(places, loudest))
                     if loudest > LIMIT_LEVEL else
                     tr("The A-weighted emission sound pressure level at the workplace does not"
                        " exceed 70 dB(A)."))
    if peak is not None:
        found.append(tr("The peak C-weighted instantaneous sound pressure is LpCpeak = {level}"
                        " dB(C).", level=whole(peak)) if peak > LIMIT_PEAK else
                     tr("The peak C-weighted instantaneous sound pressure does not exceed 63 Pa"
                        " (130 dB(C))."))
    if powers:
        top = max(powers, key=lambda item: item.power)
        found.append(tr("The A-weighted sound power level is LWA = {level} dB(A), uncertainty"
                        " K = {spread} dB.", level=whole(top.power),
                        spread=whole(top.uncertainty)))
    elif loudest is not None and loudest <= LIMIT_POWER:
        found.append(tr("The sound power level need not be declared: LpA at the workplace does"
                        " not exceed 80 dB(A)."))
    states = list(dict.fromkeys(item.state for item in [*places, *powers] if item.state))
    if states:
        found.append(tr("Operating conditions during the measurement: {states}.",
                        states="; ".join(states)))
    norms = ["EN ISO 11202"] * bool(places) + ["EN ISO 3746"] * bool(powers)
    if norms:
        found.append(tr("Declared dual-number noise emission values in accordance with ISO"
                        " 4871, measured to {norms}.", norms=", ".join(norms)))
    return found


def _spread(places, loudest: float) -> int:
    found = next(item for item in places if item.result == loudest)
    return whole(found.uncertainty or 0)
