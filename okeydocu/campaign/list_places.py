# OkeyDocu - okeydocu/campaign/list_places.py
# Where the test plans of a campaign lie in its structure.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A test plan assigned to a campaign lies at an element: the installation the campaign
tests, until it is moved. A step that names no element of its own is at home there, and its
answer is booked there. Readings follow the element chosen while measuring, so a plan can have
entries at several elements; it is listed at its home and at each of them, with what it has
there. Moving it from one element to another takes its entries along and the home of the
steps that were at home there."""

from __future__ import annotations

import json
from dataclasses import dataclass

from ..l10n import tr
from ..store import CampaignClosed
from .plan_blocks import PlanBlock


@dataclass(frozen=True)
class ListAt:
    block: PlanBlock
    asset_id: int  # the element the plan is listed at
    count: int  # the entries of the plan booked there


class ListPlaceMixin:
    def step_home(self, row, step) -> int | None:
        """The element a step of a test plan belongs to. A point of a repeat or a template
        says its element itself or has none."""
        if step.asset_id is not None or step.origin:
            return step.asset_id
        return self.campaign(row["campaign_id"])["asset_id"]

    def lists_at(self, campaign_id: int) -> list[ListAt]:
        """Every test plan at its home and wherever it has entries, in the order of the
        plans."""
        blocks = self.plan_blocks(campaign_id)
        of_step = {step_id: index for index, block in enumerate(blocks)
                   for step_id in block.step_ids}
        counts: dict[tuple[int, int], int] = {}
        for row in self.steps(campaign_id):
            if row["id"] in of_step:
                home = self.step_home(row, self.plan_step(row))
                counts.setdefault((of_step[row["id"]], home), 0)
        for row in self.db.query("SELECT step_id, asset_id FROM measurements WHERE campaign_id=?"
                                 " AND step_id IS NOT NULL AND asset_id IS NOT NULL",
                                 campaign_id):
            if row["step_id"] in of_step:
                key = (of_step[row["step_id"]], row["asset_id"])
                counts[key] = counts.get(key, 0) + 1
        return [ListAt(blocks[index], asset_id, count)
                for (index, asset_id), count in sorted(counts.items())]

    def list_entries(self, block: PlanBlock, asset_id: int) -> list[int]:
        marks = ",".join("?" * block.total)
        rows = self.db.query(f"SELECT id FROM measurements WHERE step_id IN ({marks})"
                             " AND asset_id=? ORDER BY id", *block.step_ids, asset_id)
        return [row["id"] for row in rows]

    def move_list(self, campaign_id: int, block: PlanBlock, source: int, target: int) -> None:
        """The entries the plan has at `source` are booked at `target`, and the steps at home
        at `source` are at home there."""
        if self.campaign(campaign_id)["status"] != "open":
            raise CampaignClosed(tr("The campaign is ended."))
        entries = self.list_entries(block, source)
        if entries:
            self.move_measurements(entries, target)
        for row in self.steps(campaign_id):
            if row["id"] in block.step_ids and \
                    self.step_home(row, self.plan_step(row)) == source:
                data = {**json.loads(row["plan_json"]), "asset_id": target}
                self.db.execute("UPDATE steps SET plan_json=? WHERE id=?",
                                json.dumps(data, ensure_ascii=False), row["id"])
