# OkeyDocu - okeydocu/ui/campaign_checks.py
# What is left in an open campaign, said in the head with links to the rows concerned.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from ..campaign.line_conductors import failed_counts
from ..campaign.point_plans import has_points
from ..l10n import plural, tr
from .common import POINT_ID, ROW_ID
from .setting_warning import differing
from .structure_tree import UNPLACED

UNPLACED_LINK, FAILED_LINK, POINTS_LINK, STACK_LINK = "unplaced", "failed", "points", "stack"
SETTINGS_LINK = "settings"
ALERT, DONE, NOTE = "#c0392b", "#27ae60", "#d35400"


class CampaignChecks:
    """Places missing, defects found and what stops the confirmation, in one line."""

    def _show_checks(self, campaign) -> None:
        label = self.header.checks
        found = failed_counts(self.app.db, campaign["id"]) if campaign else {}
        failed = found.get(campaign["id"], 0) if campaign else 0
        self.values.show_defects(failed)
        if campaign is None or campaign["status"] != "open":
            label.setText("")
            return
        unplaced = self._count(campaign["id"], "asset_id IS NULL")
        blockers = self.app.service.blockers(campaign["id"])
        # The other areas say what they lack themselves; the rest is electrical safety's.
        areas = self.app.service.area_blockers(campaign["id"])
        electrical = [problem for problem in blockers if problem not in areas]
        parts = []
        if unplaced:
            text = plural(unplaced, "{count} measurement without location",
                          "{count} measurements without location")
            parts.append(f'<a href="{UNPLACED_LINK}">{text}</a>')
        loose = len(self.app.service.stacked_photos(campaign["id"]))
        if loose:
            text = plural(loose, "{count} photo not assigned", "{count} photos not assigned")
            parts.append(f'<a href="{STACK_LINK}" style="color:{NOTE}">{text}</a>')
        if failed:
            text = plural(failed, "{count} defect on the installation",
                          "{count} defects on the installation")
            parts.append(f'<a href="{FAILED_LINK}" style="color:{ALERT}">{text}</a>')
        set_apart = len(differing(self.app.db, campaign["id"]))
        if set_apart:
            text = plural(set_apart, "{count} RCD test to check", "{count} RCD tests to check")
            parts.append(f'<a href="{SETTINGS_LINK}" style="color:{NOTE}">{text}</a>')
        steps = sum(step["status"] in ("pending", "active")
                    for step in self.app.service.plan_step_rows(campaign["id"]))
        if has_points(campaign["plan_key"]):
            missing = sum(row["status"] in ("pending", "active")
                          for row, _ in self.app.service.points(campaign["id"]))
            if missing:
                text = plural(missing, "{count} measuring point open",
                              "{count} measuring points open")
                parts.append(f'<a href="{POINTS_LINK}">{text}</a>')
            # What blocks besides open points and open plan steps is a setting without a reason.
            if len(electrical) > steps + (1 if missing else 0):
                text = tr("Setting differs")
                parts.append(f'<span style="color:{ALERT}">{text}</span>')
        if steps:
            parts.append(plural(steps, "Test plan: {count} step open",
                                "Test plan: {count} steps open"))
        if electrical and not has_points(campaign["plan_key"]):
            apart = len(self.app.service.unassigned_measurements(campaign["id"]))
            if apart:
                parts.append(plural(apart, "{count} measurement without a step",
                                    "{count} measurements without a step"))
        parts += areas
        parts += [f'<span style="color:{NOTE}">{text}</span>'
                  for text in self.app.service.area_departures(campaign["id"])]
        if self.app.service.is_empty(campaign["id"]):
            parts.append(tr("nothing recorded yet"))
        elif not blockers:
            text = tr("✓ The campaign can be ended")
            parts.append(f'<span style="color:{DONE}">{text}</span>')
        label.setText("  ·  ".join(parts))
        label.setToolTip("\n".join(blockers))

    def _count(self, campaign_id: int, condition: str, *parameters) -> int:
        return self.app.db.one(
            f"SELECT count(*) AS n FROM measurements WHERE campaign_id = ? AND {condition}",
            campaign_id, *parameters,
        )["n"]

    def _follow_check(self, link: str) -> None:
        if link == UNPLACED_LINK:
            self.structure.select(UNPLACED)
        elif link == FAILED_LINK:
            # The whole installation, narrowed to what failed: all defects at one glance.
            self.structure.select(self._campaign()["asset_id"])
            self.values.narrow_to_defects()
        elif link == POINTS_LINK:
            self._next_point()
        elif link == STACK_LINK:
            self.show_stack()
        elif link == SETTINGS_LINK:
            self._next_of(differing(self.app.db, self.campaign_id))

    def _next_point(self) -> None:
        """Each click goes on to the next open point, the whole campaign in view."""
        self.structure.select(self._campaign()["asset_id"])
        table = self.values.table
        rows = [row for row in range(table.rowCount()) if table.item(row, 0).data(POINT_ID)]
        if rows:
            after = [row for row in rows if row > table.currentRow()]
            table.selectRow((after or rows)[0])
            table.scrollToItem(table.item((after or rows)[0], 0))

    def _next_of(self, rows: list) -> None:
        """The measurement after the one shown, among `rows`; after the last, the first."""
        if not rows:
            return
        ids = [row["id"] for row in rows]
        current = self.values.table.currentItem()
        shown = self.values.table.item(current.row(), 0).data(ROW_ID) if current else None
        chosen = rows[(ids.index(shown) + 1) % len(rows)] if shown in ids else rows[0]
        place = chosen["asset_id"]
        self.structure.select(UNPLACED if place is None else place)
        self.values.select_measurement(chosen["id"])
