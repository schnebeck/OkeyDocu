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
from .dashboard_card import dim_colour
from .setting_warning import differing
from .structure_tree import UNPLACED

UNPLACED_LINK, FAILED_LINK, POINTS_LINK, STACK_LINK = "unplaced", "failed", "points", "stack"
SETTINGS_LINK = "settings"
ALERT, DONE, NOTE = "#c0392b", "#27ae60", "#d35400"
# A mark tells the kind: to look at, a defect, done. What is only still to do has none.
OPEN, WARN, FAIL, READY = ("", ""), ("\u25b2", NOTE), ("\u25cf", ALERT), ("\u2713", DONE)
BETWEEN = "&nbsp;&nbsp;\u00b7&nbsp;&nbsp;"  # parts two entries
LINK = '<a href="{link}" style="text-decoration:none">{words}</a>'


class CampaignChecks:
    """Places missing, defects found and what stops the confirmation, in one line."""

    def _show_checks(self, campaign) -> None:
        label = self.closing.checks
        found = failed_counts(self.app.db, campaign["id"]) if campaign else {}
        failed = found.get(campaign["id"], 0) if campaign else 0
        self.values.show_defects(failed)
        # Nothing is left of a campaign that is ended.
        if campaign is None or campaign["status"] != "open":
            label.setText("")
            label.setToolTip("")
            return
        unplaced = self._count(campaign["id"], "asset_id IS NULL")
        blockers = self.app.service.blockers(campaign["id"])
        # The other areas say what they lack themselves; the rest is electrical safety's.
        areas = self.app.service.area_blockers(campaign["id"])
        electrical = [problem for problem in blockers if problem not in areas]
        parts = []
        faint = dim_colour(label.palette()).name()

        def entry(kind, text: str, link: str = "") -> str:
            """What is only open goes without a mark; a defect, a note and the end reached
            carry theirs in the colour of their kind. Words that lead somewhere are a link."""
            mark, colour = kind
            words = LINK.format(link=link, words=text) if link else text
            return f'<span style="color:{colour}">{mark}</span>&nbsp;{words}' if mark else words

        if unplaced:
            text = plural(unplaced, "{count} measurement without location",
                          "{count} measurements without location")
            parts.append(entry(OPEN, text, UNPLACED_LINK))
        loose = len(self.app.service.stacked_photos(campaign["id"]))
        if loose:
            text = plural(loose, "{count} photo not assigned", "{count} photos not assigned")
            parts.append(entry(WARN, text, STACK_LINK))
        if failed:
            text = plural(failed, "{count} defect on the installation",
                          "{count} defects on the installation")
            parts.append(entry(FAIL, text, FAILED_LINK))
        set_apart = len(differing(self.app.db, campaign["id"]))
        if set_apart:
            text = plural(set_apart, "{count} RCD test to check", "{count} RCD tests to check")
            parts.append(entry(WARN, text, SETTINGS_LINK))
        steps = sum(step["status"] in ("pending", "active")
                    for step in self.app.service.plan_step_rows(campaign["id"]))
        if has_points(campaign["plan_key"]):
            missing = sum(row["status"] in ("pending", "active")
                          for row, _ in self.app.service.points(campaign["id"]))
            if missing:
                text = plural(missing, "{count} measuring point open",
                              "{count} measuring points open")
                parts.append(entry(OPEN, text, POINTS_LINK))
            # What blocks besides open points and open plan steps is a setting without a reason.
            if len(electrical) > steps + (1 if missing else 0):
                parts.append(entry(FAIL, tr("Setting differs")))
        if steps:
            parts.append(entry(OPEN, plural(steps, "Test plan: {count} step open",
                                            "Test plan: {count} steps open")))
        if electrical and not has_points(campaign["plan_key"]):
            apart = len(self.app.service.unassigned_measurements(campaign["id"]))
            if apart:
                parts.append(entry(OPEN, plural(apart, "{count} measurement without a step",
                                                "{count} measurements without a step")))
        parts += [entry(OPEN, text) for text in areas]
        if self.app.service.is_empty(campaign["id"]):
            parts.append(entry(OPEN, tr("nothing recorded yet")))
        elif not blockers:
            parts.append(entry(READY, tr("The campaign can be ended")))
        label.setText(f'<span style="color:{faint}">{BETWEEN}</span>'.join(parts))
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
