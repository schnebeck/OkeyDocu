# OkeyDocu - okeydocu/campaign/areas.py
# The inspection areas of a campaign: booked in, omitted with a reason, booked out while empty.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""An inspection area is a field of its own within one campaign, such as electrical safety or
noise emission, with its own measurements and its own condition for closing. A campaign
without a row in campaign_areas covers electrical safety alone; the rows appear with the first
change and go again when the campaign is back to that, so it is sealed as before. An area
booked but omitted carries the reason; it holds nothing then, and it leaves only while it
holds nothing. A campaign keeps at least one area."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from ..l10n import N_, tr
from .noise_checks import noise_blockers, noise_departures
from .records import _iso

ELECTRICAL = "electrical"
NOISE_EMISSION = "noise_emission"
# In the order shown and printed; the title is an English source text.
AREAS = {
    ELECTRICAL: N_("Electrical safety"),
    NOISE_EMISSION: N_("Noise emission"),
}


class AreaInUse(Exception):
    """The area holds measurements of the campaign, or is its last one."""


@dataclass(frozen=True)
class BookedArea:
    key: str
    omitted_reason: str = ""

    @property
    def omitted(self) -> bool:
        return bool(self.omitted_reason)

    @property
    def title(self) -> str:
        return area_title(self.key)


def area_title(key: str) -> str:
    return tr(AREAS[key]) if key in AREAS else key


NOISE_FUNCTIONS = ("spl_check", "spl_background", "spl_workplace", "spl_power",
                   "spl_power_background")


def area_of(function: str) -> str:
    """The area a measuring function belongs to; any not named for another is electrical."""
    return NOISE_EMISSION if function in NOISE_FUNCTIONS else ELECTRICAL


def area_order(key: str) -> int:
    return list(AREAS).index(key) if key in AREAS else len(AREAS)


class AreasMixin:
    """Mixed into the campaign service, which has `db`, `campaign` and `measurements`."""

    def areas(self, campaign_id: int) -> list[BookedArea]:
        rows = self.db.query("SELECT area, omitted_reason FROM campaign_areas"
                             " WHERE campaign_id=?", campaign_id)
        if not rows:
            return [BookedArea(ELECTRICAL)]
        found = [BookedArea(row["area"], row["omitted_reason"]) for row in rows]
        return sorted(found, key=lambda area: area_order(area.key))

    def area(self, campaign_id: int, key: str) -> BookedArea | None:
        return next((area for area in self.areas(campaign_id) if area.key == key), None)

    def performs(self, campaign_id: int, key: str) -> bool:
        """Booked and not omitted."""
        found = self.area(campaign_id, key)
        return found is not None and not found.omitted

    def holds(self, campaign_id: int, key: str) -> bool:
        """Something of the campaign belongs to the area: a measurement, or a worked step."""
        if any(area_of(row["function"]) == key for row in self.measurements(campaign_id)):
            return True
        return key == ELECTRICAL and self.db.one(
            "SELECT 1 FROM steps WHERE campaign_id=? AND (note != '' OR status IN"
            " ('done', 'skipped')) LIMIT 1", campaign_id) is not None

    def book_area(self, campaign_id: int, key: str) -> None:
        with self.db.connection:
            self._spell_out(campaign_id)
            self.db.connection.execute(
                "INSERT OR IGNORE INTO campaign_areas (campaign_id, area, booked_at)"
                " VALUES (?, ?, ?)", (campaign_id, key, self._now()))

    def release_area(self, campaign_id: int, key: str) -> None:
        if self.holds(campaign_id, key):
            raise AreaInUse(tr("Something was measured in it."))
        if [area.key for area in self.areas(campaign_id)] == [key]:
            raise AreaInUse(tr("A campaign keeps at least one inspection area."))
        with self.db.connection:
            self._spell_out(campaign_id)
            self.db.connection.execute(
                "DELETE FROM campaign_areas WHERE campaign_id=? AND area=?", (campaign_id, key))
            self._fold_in(campaign_id)

    def omit_area(self, campaign_id: int, key: str, reason: str) -> None:
        """Booked but not inspected this time, for the reason given."""
        reason = reason.strip()
        if not reason:
            raise ValueError(tr("An omitted area needs a reason."))
        if self.holds(campaign_id, key):
            raise AreaInUse(tr("Something was measured in it."))
        with self.db.connection:
            self._spell_out(campaign_id)
            self.db.connection.execute(
                "UPDATE campaign_areas SET omitted_reason=? WHERE campaign_id=? AND area=?",
                (reason, campaign_id, key))

    def resume_area(self, campaign_id: int, key: str) -> None:
        with self.db.connection:
            self.db.connection.execute(
                "UPDATE campaign_areas SET omitted_reason='' WHERE campaign_id=? AND area=?",
                (campaign_id, key))
            self._fold_in(campaign_id)

    def area_blockers(self, campaign_id: int) -> list[str]:
        """What the areas besides electrical safety still lack; that one has its own checks."""
        found = []
        for area in self.areas(campaign_id):
            if area.key == ELECTRICAL or area.omitted:
                continue
            if not self.holds(campaign_id, area.key):
                found.append(tr("{area}: nothing measured yet", area=area.title))
            elif area.key == NOISE_EMISSION:
                found += noise_blockers(self, campaign_id)
        return found

    def area_departures(self, campaign_id: int) -> list[str]:
        """Where an area performed departs from what its norms ask, without blocking."""
        return noise_departures(self, campaign_id) \
            if self.performs(campaign_id, NOISE_EMISSION) else []

    def _spell_out(self, campaign_id: int) -> None:
        """Turns the implicit area of a campaign without rows into a row of its own."""
        if self.db.one("SELECT 1 FROM campaign_areas WHERE campaign_id=?", campaign_id) is None:
            self.db.connection.execute(
                "INSERT INTO campaign_areas (campaign_id, area, booked_at) VALUES (?, ?, ?)",
                (campaign_id, ELECTRICAL, self.campaign(campaign_id)["started_at"]))

    def _fold_in(self, campaign_id: int) -> None:
        """Electrical safety alone, inspected, is what a campaign without rows means."""
        if self.areas(campaign_id) == [BookedArea(ELECTRICAL)]:
            self.db.connection.execute("DELETE FROM campaign_areas WHERE campaign_id=?",
                                       (campaign_id,))

    @staticmethod
    def _now() -> str:
        return _iso(datetime.now())
