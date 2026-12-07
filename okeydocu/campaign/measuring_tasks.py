# OkeyDocu - okeydocu/campaign/measuring_tasks.py
# The measuring tasks chosen for a campaign, and how far each has come.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Choosing a task brings what the catalogue names for it: its test plan is assigned, its
inspection area booked, or taken up again where it was omitted. A task goes as it came, with
its plan, and with its area where no other task chosen names it and nothing was measured in
it. A task something was measured or answered for stays: its readings are not thrown away by
a tick.

The functions of a task are worked in the order the catalogue gives. One is done once it was
measured as often as the task asks; one whose condition says it is not due is left out; the
first still open of which nothing was measured is the next, else the first open at all."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from ..l10n import in_language, tr
from ..store import CampaignClosed
from . import task_catalog
from .areas import AreaInUse, area_order
from .noise_checks import power_wanted
from .plan import Plan
from .plan_blocks import PlanBlock
from .task_catalog import Task
from .workplace_eval import workplace_results

OPEN, NEXT, DONE, NOT_DUE = "open", "next", "done", "not_due"


class TaskBegun(Exception):
    """Something was measured or answered for the task."""


def _sound_power_due(service, campaign_id: int) -> bool | None:
    """Unknown until a level at a workplace is there to decide by."""
    if not any(found.result is not None for found in workplace_results(service, campaign_id)):
        return None
    return power_wanted(service, campaign_id)


# What a function of the catalogue may name as `when`: true, false, or not known yet.
CONDITIONS = {"sound_power_due": _sound_power_due}


@dataclass(frozen=True)
class TaskStep:
    function: str
    state: str


@dataclass(frozen=True)
class ChosenTask:
    task: Task
    block: PlanBlock | None = None  # the plan the task brought, while it is assigned


class TaskMixin:
    """Mixed into the campaign service, which has `db`, plans, areas and measurements."""

    def chosen_tasks(self, campaign_id: int) -> list[ChosenTask]:
        """In the order of the catalogue; a task the catalogue does not know is passed by."""
        rows = {row["task"]: row["block"] for row in self.db.query(
            "SELECT task, block FROM campaign_tasks WHERE campaign_id=?", campaign_id)}
        blocks = {block.key: block for block in self.plan_blocks(campaign_id) if block.key}
        return [ChosenTask(task, blocks.get(rows[task.key]))
                for task in task_catalog.catalogue().tasks if task.key in rows]

    def task_plan(self, task: Task) -> Plan | None:
        return next((plan for plan in self.plans() if plan.key == task.plan), None)

    def task_begun(self, campaign_id: int, chosen: ChosenTask) -> bool:
        if chosen.block is not None:
            return chosen.block.done > 0 or self.booked_on(chosen.block) > 0
        functions = {due.function for due in chosen.task.functions}
        return any(row["function"] in functions for row in self.measurements(campaign_id))

    def choose_tasks(self, campaign_id: int, keys: set[str]) -> None:
        """Makes the tasks named the tasks of the campaign."""
        if self.campaign(campaign_id)["status"] != "open":
            raise CampaignClosed(tr("The campaign is ended."))
        chosen = {found.task.key: found for found in self.chosen_tasks(campaign_id)}
        leaving = [found for key, found in chosen.items() if key not in keys]
        for found in leaving:
            if self.task_begun(campaign_id, found):
                raise TaskBegun(tr("Something was measured for \u201c{task}\u201d.",
                                   task=in_language(found.task.title)))
        for found in leaving:
            self._drop_task(campaign_id, found)
        for task in task_catalog.catalogue().tasks:
            if task.key in keys and task.key not in chosen:
                self._take_task(campaign_id, task)
        kept = {found.task.area for found in self.chosen_tasks(campaign_id)}
        # The area every campaign starts with is tried last, so it is the one that stays.
        unused = {found.task.area for found in leaving} - kept - {""}
        for area in sorted(unused, key=area_order, reverse=True):
            self._leave_area(campaign_id, area)

    def _take_task(self, campaign_id: int, task: Task) -> None:
        plan = self.task_plan(task) if task.plan else None
        block = self.assign_plan(campaign_id, plan) if plan is not None else ""
        self.db.execute("INSERT INTO campaign_tasks (campaign_id, task, block, chosen_at)"
                        " VALUES (?, ?, ?, ?)", campaign_id, task.key, block, self._now())
        if not task.area:
            return
        booked = self.area(campaign_id, task.area)
        if booked is None:
            self.book_area(campaign_id, task.area)
        elif booked.omitted:
            self.resume_area(campaign_id, task.area)

    def _drop_task(self, campaign_id: int, chosen: ChosenTask) -> None:
        if chosen.block is not None:
            self.remove_plan(campaign_id, chosen.block)
        self.db.execute("DELETE FROM campaign_tasks WHERE campaign_id=? AND task=?",
                        campaign_id, chosen.task.key)

    def _leave_area(self, campaign_id: int, key: str) -> None:
        """An area no task names any more goes, unless it was omitted with a reason, holds
        something or is the last one."""
        booked = self.area(campaign_id, key)
        if booked is None or booked.omitted:
            return
        try:
            self.release_area(campaign_id, key)
        except AreaInUse:
            pass

    def task_steps(self, campaign_id: int, task: Task) -> list[TaskStep]:
        """The functions of the task, each with how it stands."""
        taken = Counter(row["function"] for row in self.measurements(campaign_id))
        due = {name: CONDITIONS[name](self, campaign_id)
               for name in {found.when for found in task.functions} if name in CONDITIONS}
        states = []
        for found in task.functions:
            if taken[found.function] >= found.times:
                states.append(DONE)
            elif not taken[found.function] and due.get(found.when) is False:
                states.append(NOT_DUE)
            else:
                states.append(OPEN)
        still = [index for index, state in enumerate(states) if state == OPEN]
        fresh = [index for index in still if not taken[task.functions[index].function]]
        for index in (fresh or still)[:1]:
            states[index] = NEXT
        return [TaskStep(found.function, state) for found, state in zip(task.functions, states)]
