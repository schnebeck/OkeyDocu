# OkeyDocu - okeydocu/campaign/power_surface.py
# The box round a machine its sound power is measured on, and the microphone positions on it.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""After EN ISO 3746, 7.2.4 and annex C. The reference box l1 x l2 x l3 (width, depth, height)
encloses the machine; the measurement surface lies at the distance d round it, 1 m preferred,
at least 0.15 m. A face that stands on a wall is not measured: against a wall the back,
in a corner back and left. Summed up, the faces give the standard's S: free-standing
4 (ab + bc + ca), against a wall 2 (2ab + bc + 2ca), in a corner 2 (2ab + bc + ca). Each face
measured is divided into the fewest equal rectangles whose sides are at most 3 d, with a
microphone in the middle of each (C.1); a side face not divided upwards is measured at half
height. The positions are numbered face by face: front, right, back, left, top."""

from __future__ import annotations

import math
from dataclasses import dataclass

FREE, WALL, CORNER = "free-standing", "at a wall", "in a corner"
LEAST_DISTANCE_M = 0.15


@dataclass(frozen=True)
class Position:
    number: int
    face: str
    x: float  # metres from the middle of the machine, to the right
    y: float  # metres from the middle, to the front
    z: float  # metres above the floor


@dataclass(frozen=True)
class Surface:
    l1: float
    l2: float
    l3: float
    distance: float = 1.0
    placement: str = FREE

    def bounds(self) -> tuple[float, float, float, float, float]:
        """Left, right, back and front edge and the top of the surface."""
        d, wall = self.distance, self.placement in (WALL, CORNER)
        left = -self.l1 / 2 - (0.0 if self.placement == CORNER else d)
        back = -self.l2 / 2 - (0.0 if wall else d)
        return left, self.l1 / 2 + d, back, self.l2 / 2 + d, self.l3 + d

    def faces(self) -> dict[str, tuple[float, float]]:
        """Width and height of each face measured."""
        left, right, back, front, top = self.bounds()
        found = {"front": (right - left, top), "right": (front - back, top),
                 "back": (right - left, top), "left": (front - back, top),
                 "top": (right - left, front - back)}
        if self.placement in (WALL, CORNER):
            del found["back"]
        if self.placement == CORNER:
            del found["left"]
        return found

    @property
    def area(self) -> float:
        return sum(width * height for width, height in self.faces().values())

    def positions(self) -> list[Position]:
        left, right, back, front, top = self.bounds()
        side, found = 3 * self.distance, []
        for face, (width, height) in self.faces().items():
            across = max(1, math.ceil(width / side - 1e-9))
            up = max(1, math.ceil(height / side - 1e-9))
            for row in range(up):
                for column in range(across):
                    u = (column + 0.5) * width / across  # from the face's left edge
                    v = (row + 0.5) * height / up  # upwards, or backwards on the top
                    x, y, z = {"front": (left + u, front, v), "back": (right - u, back, v),
                               "right": (right, front - u, v), "left": (left, back + u, v),
                               "top": (left + u, front - v, top)}[face]
                    found.append(Position(len(found) + 1, face, x, y, z))
        return found


def _metres(text: str) -> float | None:
    try:
        return float(str(text).replace(",", ".").split()[0])
    except (ValueError, IndexError):
        return None


def surface_of(stated) -> Surface:
    """The surface round a machine as its features state it, `stated` answering by feature
    key; a missing size counts as 1 m, the distance as 1 m, the placement as free-standing."""
    sides = [_metres(stated(key)) or 1.0 for key in ("box_l1", "box_l2", "box_l3")]
    distance = max(LEAST_DISTANCE_M, _metres(stated("noise_distance")) or 1.0)
    placement = stated("placement") if stated("placement") in (FREE, WALL, CORNER) else FREE
    return Surface(*sides, distance, placement)
