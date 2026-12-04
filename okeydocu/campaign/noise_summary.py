# OkeyDocu - okeydocu/campaign/noise_summary.py
# The noise emission of a campaign in words and figures, as the result card and the report show it.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Card and report say the same: the site with its absorption area, the calibration checks, a
row per workplace and operating state, and what the Machinery Regulation asks to be declared
(annex III, 1.7.4.2): the level at the workplace where it exceeds 70 dB(A), else that it does
not; the peak where it exceeds 130 dB(C). Declared levels are rounded to whole decibels
(EN ISO 4871, 5)."""

from __future__ import annotations

from datetime import datetime

from ..l10n import N_, tr, value_text
from .noise_checks import CHECK, LEVEL as CHECK_LEVEL
from .noise_declaration import whole
from .power_eval import power_results
from .workplace_eval import workplace_results

DECLARE_LEVEL, DECLARE_PEAK = 70.0, 130.0
WORDS = (N_("Workplace"), N_("Operating state"), N_("Grade"))
HEADERS = (WORDS[0], WORDS[1], "n", "L'pA", "L''pA", "\u0394L", "K1", "K3", "LpA", "LpCpeak",
           WORDS[2], "U")
FACE_WORDS = {"top": N_("ceiling"), "front": N_("front"), "back": N_("back"),
              "left": N_("left"), "right": N_("right")}
METHOD_WORDS = {"alpha": N_("approximate method"), "reference_source": N_("reference source")}


def decibels(value: float | None) -> str:
    return "\u2013" if value is None else value_text(f"{value:.1f}")


def headers() -> list[str]:
    return [tr(name) if name in WORDS else name for name in HEADERS]


def result_rows(service, campaign_id: int) -> list[list[str]]:
    rows = []
    for found in workplace_results(service, campaign_id):
        rows.append([service.db.asset(found.place)["name"], found.state, str(len(found.machine)),
                     decibels(found.level), decibels(found.background_level),
                     decibels(found.difference), decibels(found.k1), decibels(found.k3),
                     decibels(found.result), decibels(found.peak),
                     str(found.grade) if found.grade else "\u2013",
                     decibels(found.uncertainty)])
    return rows


def declarations(service, campaign_id: int) -> list[str]:
    """What is to be declared, and what the figures stand under."""
    lines = []
    for found in workplace_results(service, campaign_id):
        place = service.db.asset(found.place)["name"]
        where = f"{place}, {found.state}" if found.state else place
        if found.result is not None:
            lines.append(tr("{where}: LpA = {level} dB(A)", where=where,
                            level=whole(found.result))
                         if found.result > DECLARE_LEVEL else
                         tr("{where}: LpA does not exceed 70 dB(A)", where=where))
        if found.peak is not None and found.peak > DECLARE_PEAK:
            lines.append(tr("{where}: LpCpeak = {level} dB(C)", where=where,
                            level=decibels(found.peak)))
        if found.difference is not None and found.difference < 3:
            lines.append(tr("{where}: background noise too close, the result is an upper"
                            " bound", where=where))
        if len(found.machine) < 2:
            lines.append(tr("{where}: one reading only, \u03c3omc taken as 0.5 dB",
                            where=where))
    return lines


def site_rows(copy: dict | None) -> list[tuple[str, str]]:
    if copy is None:
        return [(tr("Measuring site"), tr("none chosen"))]
    size = " \u00d7 ".join(value_text(f"{copy[key]:g}") for key in ("length_m", "width_m",
                                                                     "height_m")) + " m"
    opened = ", ".join(tr(FACE_WORDS[face]) for face in copy["open_faces"])
    rows = [(tr("Measuring site"), copy["name"]), (tr("Size"), size)]
    if opened:
        rows.append((tr("Open faces"), opened))
    check = copy["check"]
    if check:
        day = datetime.fromisoformat(check["made_at"]).strftime("%d.%m.%Y")
        how = tr(METHOD_WORDS.get(check["method"], check["method"]))
        area = value_text(f"{check['absorption_m2']:.1f}")
        rows.append((tr("Absorption area"), f"A = {area} m\u00b2 ({how}, {day})"))
    return rows


def check_rows(service, campaign_id: int) -> list[list[str]]:
    rows = []
    for row in service.measurements(campaign_id):
        if row["function"] != CHECK:
            continue
        level = next((value["base_value"] for value in service.values(row["id"])
                      if value["key"] == CHECK_LEVEL), None)
        moment = datetime.fromisoformat(row["local_time"]).strftime("%d.%m.%Y %H:%M")
        rows.append([moment, row["device_serial"] or "", decibels(level) + " dB"])
    return rows


POWER_HEADERS = (N_("Machine"), WORDS[1], "n", "L'p", "\u0394L", "K1", "K2", "S", "LWA", "U")


def power_headers() -> list[str]:
    return [tr(name) if name in (N_("Machine"), WORDS[1]) else name for name in POWER_HEADERS]


def power_rows(service, campaign_id: int) -> list[list[str]]:
    rows = []
    for found in power_results(service, campaign_id):
        rows.append([service.db.asset(found.machine)["name"], found.state,
                     f"{len(found.levels)}/{len(found.shares)}", decibels(found.level),
                     decibels(found.difference), decibels(found.k1), decibels(found.k2),
                     value_text(f"{found.surface.area:.1f}") + " m\u00b2",
                     decibels(found.power) if found.valid else "\u2013",
                     decibels(found.uncertainty)])
    return rows


def power_lines(service, campaign_id: int) -> list[str]:
    """The sound power to be declared, and why a result is not one."""
    lines = []
    for found in power_results(service, campaign_id):
        name = service.db.asset(found.machine)["name"]
        where = f"{name}, {found.state}" if found.state else name
        if found.valid and found.power is not None:
            lines.append(tr("{where}: LWA = {level} dB(A)", where=where,
                            level=whole(found.power)))
        if found.k2 is not None and found.k2 > 7:
            lines.append(tr("{where}: K2A = {k2} dB above 7 dB, not allowed by EN ISO 3746",
                            where=where, k2=decibels(found.k2)))
        if found.missing:
            lines.append(tr("{where}: positions missing: {numbers}", where=where,
                            numbers=", ".join(map(str, found.missing))))
        if found.spread_too_wide:
            lines.append(tr("{where}: the levels spread too wide, more positions needed"
                            " (EN ISO 3746, 8.2.2)", where=where))
        if found.difference is not None and found.difference < 3:
            lines.append(tr("{where}: background noise too close, the result is an upper"
                            " bound", where=where))
    return lines

