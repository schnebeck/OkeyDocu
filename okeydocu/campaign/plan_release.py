# OkeyDocu - okeydocu/campaign/plan_release.py
# A draft test plan worked off in a campaign is released from there.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A draft proves itself by being worked off. Once every step of it is answered, measured or
left out, the open campaign can release it: its steps there lose the word that marks the
draft, and so does the name of the plan the campaign and its report state. The stored plan is
released with it where it is still the one worked off: a draft of that name, in whichever
language, whose points are those of the campaign. A plan changed since stays a draft."""

from __future__ import annotations

import yaml

from ..l10n import available, in_language, speaking, tr
from ..store import CampaignClosed
from .plan import says_draft, without_draft
from .plan_blocks import PlanBlock
from .plan_language import pick


def _names(title: str) -> set[str]:
    """The name of a stored plan in every language, without the word for a draft."""
    found = set()
    for code in available():
        with speaking(code):
            found.add(without_draft(in_language(pick(title))))
    return found


class PlanReleaseMixin:
    def releasable(self, campaign_id: int, block: PlanBlock) -> bool:
        return (block.finished and says_draft(block.title)
                and self.campaign(campaign_id)["status"] == "open")

    def _block_rows(self, block: PlanBlock) -> list:
        marks = ",".join("?" * block.total)
        return self.db.query(f"SELECT * FROM steps WHERE id IN ({marks}) ORDER BY position",
                             *block.step_ids)

    def _stored_draft(self, block: PlanBlock) -> dict | None:
        name = without_draft(block.title)
        keys = [self.plan_step(row).key for row in self._block_rows(block)]
        for row in self.db.plans():
            raw = yaml.safe_load(row["body"])
            points = [step["key"] for step in raw.get("steps") or ()]
            if not raw.get("released") and points == keys and name in _names(raw["title"]):
                return raw
        return None

    def release_plan(self, campaign_id: int, block: PlanBlock) -> bool:
        """Returns whether the stored plan was released as well."""
        if self.campaign(campaign_id)["status"] != "open":
            raise CampaignClosed(tr("The campaign is ended."))
        if not self.releasable(campaign_id, block):
            return False
        stored = self._stored_draft(block)
        marks = ",".join("?" * block.total)
        self.db.execute(f"UPDATE steps SET plan_title=? WHERE id IN ({marks})",
                        without_draft(block.title), *block.step_ids)
        self._retitle(campaign_id)
        if stored is not None:
            stored["released"] = True
            title = stored["title"]
            stored["title"] = {code: without_draft(text) for code, text in title.items()} \
                if isinstance(title, dict) else without_draft(title)
            self.db.save_plan(stored["key"], pick(stored["title"]),
                              yaml.safe_dump(stored, allow_unicode=True, sort_keys=False))
        return stored is not None
