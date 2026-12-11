# OkeyDocu - okeydocu/ui/campaign_plans.py
# The test plans of the campaign on screen: listed at the side, run in place of the table.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The campaign shows its structure and measurements; a plan takes the middle only while it
is run. Each campaign remembers the plan it runs, so switching campaigns and back finds it
where it was."""
from __future__ import annotations

from PySide6.QtWidgets import QMessageBox, QToolButton

from ..campaign import task_catalog
from ..campaign.plan import without_draft
from ..campaign.plan_blocks import PlanBlock
from ..l10n import in_language, tr
from ..vocabulary import function_label
from .guided_pages import ReasonOverlay
from .plan_list import PlanList, ask_remove
from .plan_run import PlanRun
from .task_panel import TaskPanel


class CampaignPlans:
    def _build_plans(self) -> None:
        self.plan_runs: dict[int, tuple[int, ...]] = {}  # campaign → step ids of the plan run
        self.plan_list = PlanList()
        self.plan_list.run_requested.connect(self.run_plan)
        self.plan_list.remove_requested.connect(self.remove_plan)
        self.plan_list.release_requested.connect(self.release_plan)
        self.plan_list.assign_requested.connect(self.assign_plan)
        self.task_panel = TaskPanel(self.plan_list)
        self.plan_run = PlanRun(self.guided)
        self.plan_run.paused.connect(self.pause_plan)
        self.plan_run.end_requested.connect(self.end_plan)
        self.guided.plan_done.connect(self.end_plan)
        self.plan_run.by_hand_requested.connect(lambda: self.values.manual_action.trigger())

    def _build_task_actions(self) -> None:
        """Choosing stands at the heading of the section; a step of a task sets its function
        for measuring, and the function set is the step marked."""
        self.tasks_button = QToolButton(text=tr("Choose \u2026"), autoRaise=True)
        self.tasks_button.clicked.connect(self.choose_tasks)
        self.task_section.add_action(self.tasks_button)
        starter = self.free.starter
        self.task_panel.function_chosen.connect(starter.choose)
        starter.choice.currentIndexChanged.connect(
            lambda _: self.task_panel.show_chosen(starter.choice.currentData()))

    def _show_tasks(self, campaign) -> None:
        """The role, each task measured function by function, and the numbers its functions
        carry where a measurement is chosen."""
        if campaign is None:
            return
        service, starter = self.app.service, self.free.starter
        chosen = service.chosen_tasks(campaign["id"])
        role = task_catalog.catalogue().role(chosen[0].task.role) if chosen else None
        measured = [(found.task, service.task_steps(campaign["id"], found.task))
                    for found in chosen if found.task.functions]
        self.task_panel.show_tasks(
            in_language(role.title) if role is not None else "", measured,
            lambda function: starter.title_of(function) or function_label(function))
        numbers: dict[str, int] = {}
        for task, _ in measured:
            for number, due in enumerate(task.functions, 1):
                numbers.setdefault(due.function, number)
        starter.number(numbers)
        self.task_panel.show_chosen(starter.choice.currentData())
        is_open = campaign["status"] == "open"
        self.tasks_button.setVisible(is_open)
        self.task_section.setVisible(
            is_open or bool(chosen) or bool(self.plan_list.list.count()))

    def _has_plans(self, campaign) -> bool:
        """Test plans to be led through; the points of a repeat or a template are none."""
        return bool(self.app.service.plan_blocks(campaign["id"]))

    def running_block(self) -> PlanBlock | None:
        run = self.plan_runs.get(self.campaign_id) if self.campaign_id else None
        if run is None:
            return None
        return next((block for block in self.app.service.plan_blocks(self.campaign_id)
                     if block.step_ids == run), None)

    def _show_plans(self, campaign) -> None:
        running = self.running_block() if campaign["status"] == "open" else None
        if running is None:
            self.plan_runs.pop(campaign["id"], None)
        blocks = self.app.service.plan_blocks(campaign["id"]) if self._has_plans(campaign) else []
        is_open = campaign["status"] == "open"
        named = {found.block.key: (in_language(found.task.title), found.task.basis)
                 for found in self.app.service.chosen_tasks(campaign["id"])
                 if found.block is not None}
        self.plan_list.show_blocks(blocks, is_open, running, named)
        if running is not None:
            self.plan_run.show_title(running.title)
        self.values.in_plan = running is not None
        self.plan_run.hand_button.setEnabled(running is not None)
        self.middle.setCurrentWidget(self.plan_run if running is not None else self.work)
        self._part_closing()

    def run_plan(self, block: PlanBlock) -> None:
        """A plan running already is set aside as by pausing it: its answers stay, its open
        points wait for it to be run again."""
        if self.campaign_id is None:
            return
        if self.running_block() is not None:
            self.app.service.pause_plans(self.campaign_id)
        self.plan_runs[self.campaign_id] = block.step_ids
        self.show_campaign(self.campaign_id)
        self.guided.select_step(self.app.service.first_open_step(block))

    def _started(self, campaign_id: int) -> None:
        """A campaign started with a plan goes straight into it."""
        blocks = self.app.service.plan_blocks(campaign_id)
        if blocks and self._has_plans(self.app.service.campaign(campaign_id)):
            self.plan_runs[campaign_id] = blocks[0].step_ids
        self.enter(campaign_id)
        if campaign_id in self.plan_runs:
            self.guided.select_step(self.app.service.first_open_step(blocks[0]))

    def pause_plan(self) -> None:
        if self.campaign_id is None:
            return
        self.app.service.pause_plans(self.campaign_id)
        self.plan_runs.pop(self.campaign_id, None)
        self._after_plan_change()

    def end_plan(self) -> None:
        block = self.running_block()
        if block is None:
            return
        if not block.finished:
            overlay = ReasonOverlay(self, tr("End test plan"))
            overlay.ok_button.setText(tr("End test plan"))
            if not overlay.exec():
                return
            self.app.service.end_plan(block, overlay.reason.toPlainText().strip())
        self.plan_runs.pop(self.campaign_id, None)
        self._after_plan_change()

    def remove_plan(self, block: PlanBlock) -> None:
        if self.campaign_id is None:
            return
        if not ask_remove(self, block, self.app.service.booked_on(block)):
            return
        if self.plan_runs.get(self.campaign_id) == block.step_ids:
            self.plan_runs.pop(self.campaign_id)
        self.app.service.remove_plan(self.campaign_id, block)
        self._after_plan_change()

    def release_plan(self, block: PlanBlock) -> None:
        """A draft worked off loses its mark, here and among the test plans."""
        if self.campaign_id is None:
            return
        name = without_draft(block.title)
        asked = tr("Release \u201c{title}\u201d? It loses its mark as a draft, in this"
                   " campaign and among the test plans.", title=name)
        if QMessageBox.question(self, tr("Release test plan"), asked) != \
                QMessageBox.StandardButton.Yes:
            return
        stored = self.app.service.release_plan(self.campaign_id, block)
        self._after_plan_change()
        if not stored:
            QMessageBox.information(self, tr("Release test plan"), tr(
                "The stored test plan stays as it is: no draft of this name has these points."))

    def _after_plan_change(self) -> None:
        self.show_campaign(self.campaign_id)
        self.list.update_campaign(self.campaign_id)
        self.changed.emit()
