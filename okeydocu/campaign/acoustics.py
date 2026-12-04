# OkeyDocu - okeydocu/campaign/acoustics.py
# The room a noise reading is taken in: its absorption area and the corrections it causes.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The equivalent absorption area A of a site, by the approximate method of EN ISO 3744, A.3.5
(EN ISO 3746, annex A): A = alpha times the area of walls, ceiling and floor, allowed only where
length and width are each below three times the height. An open face lets all sound out and
counts with alpha 1, which the standard does not say but follows from what A means. From A
follow the environmental corrections: K2 = 10 lg(1 + 4 S/A) for a measurement surface S
(EN ISO 3744, A.3.1), and K3 at a workplace after EN ISO 11202, A.1, with S = 2 pi d^2, d the
mean of the nearest and farthest distance to the main source, at least 0.5 m, K3 at most 7 dB.

Measured instead, by the direct method of EN ISO 3744, A.3.4: a steady source is read on a
hemisphere of radius r (2 m preferred, 10 positions of table B.2) once outdoors over a
reflecting plane, Lp(ref), and once at the site, Lp(in situ); then A = 4 S / (10^(0.1
(Lp(in situ) - Lp(ref))) - 1) with S = 2 pi r^2 (equation A.6). It needs no known sound power
of the source, only the same source, setting and positions both times."""

from __future__ import annotations

import math
from dataclasses import dataclass

from ..l10n import N_

FACES = ("top", "front", "back", "left", "right")
# EN ISO 3744, table A.1: mean sound absorption coefficient by the kind of room.
ALPHA = (
    (0.05, N_("Nearly empty room, smooth hard walls of concrete, brick, plaster or tiles")),
    (0.10, N_("Partly empty room; room with smooth walls")),
    (0.15, N_("Furnished box-shaped room; box-shaped machine or workshop room")),
    (0.20, N_("Irregularly shaped furnished room or machine room")),
    (0.25, N_("Machine room with absorbing material on parts of walls or ceiling")),
    (0.30, N_("Absorbing ceiling, no absorbing material on the walls")),
    (0.35, N_("Absorbing material on ceiling and walls")),
    (0.50, N_("Much absorbing material on ceiling and walls")),
)
MOST_K3_DB = 7.0
LEAST_DISTANCE_M = 0.5


@dataclass(frozen=True)
class Room:
    length: float
    width: float
    height: float
    open_faces: tuple[str, ...] = ()

    def faces(self) -> dict[str, float]:
        """Area of each face, the floor included, in square metres."""
        floor = self.length * self.width
        return {"floor": floor, "top": floor, "front": self.length * self.height,
                "back": self.length * self.height, "left": self.width * self.height,
                "right": self.width * self.height}

    def proportioned(self) -> bool:
        """Whether the approximate method may be used: length and width below 3 x height."""
        return self.length < 3 * self.height and self.width < 3 * self.height

    def absorption(self, alpha: float) -> float:
        """A in square metres: closed faces with alpha, open ones with 1."""
        return sum(area * (1.0 if face in self.open_faces else alpha)
                   for face, area in self.faces().items())


def k2(surface_m2: float, absorption_m2: float) -> float:
    return 10 * math.log10(1 + 4 * surface_m2 / absorption_m2)


def k3(nearest_m: float, farthest_m: float, absorption_m2: float) -> float:
    distance = max(LEAST_DISTANCE_M, (nearest_m + farthest_m) / 2)
    return min(MOST_K3_DB, k2(2 * math.pi * distance ** 2, absorption_m2))


def energetic_mean(levels: list[float]) -> float:
    return 10 * math.log10(sum(10 ** (0.1 * level) for level in levels) / len(levels))


def reference_absorption(in_situ: list[float], reference: list[float],
                         radius_m: float = 2.0) -> float | None:
    """A from the same source read at the site and outdoors; None where the site does not
    read louder than the open air, so no absorption area follows."""
    rise = energetic_mean(in_situ) - energetic_mean(reference)
    if rise <= 0:
        return None
    return 4 * 2 * math.pi * radius_m ** 2 / (10 ** (0.1 * rise) - 1)
