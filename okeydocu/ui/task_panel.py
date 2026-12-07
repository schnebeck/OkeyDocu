# OkeyDocu - okeydocu/ui/task_panel.py
# What the campaign has to measure: its role, its test plans and its measuring tasks.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The panel names the role and lists the test plans with what runs and removes them. Each
task that is measured function by function follows with its rule, its functions as numbered
steps in the order of the work, and what it has to state in the end. A step carries the mark
of how it stands; the one due next carries the arrow. Clicking a step asks for its function,
and the step of the function set for measuring is the one marked as chosen. Last stands the
button that assigns a further test plan."""

from __future__ import annotations

from typing import Callable

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QLabel, QSizePolicy, QVBoxLayout, QWidget

from ..campaign.measuring_tasks import DONE, NEXT, NOT_DUE, TaskStep
from ..campaign.task_catalog import Task
from ..l10n import in_language, tr
from . import step_list
from .board import UNIT
from .dashboard_card import dim
from .step_list import StepList

MARKS = {DONE: step_list.DONE, NEXT: step_list.ACTIVE, NOT_DUE: step_list.SKIPPED}


def _wrapped(label: QLabel) -> QLabel:
    label.setWordWrap(True)
    return label


class FittedSteps(StepList):
    """As high as its steps, which wrap with the width: the panel scrolls, not the list."""

    def __init__(self):
        super().__init__()
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)

    def fit(self) -> None:
        height = sum(self.sizeHintForRow(row) for row in range(self.count()))
        if height != self.height():
            self.setFixedHeight(height)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.fit()


class TaskSteps(QWidget):
    """One task measured function by function."""

    function_chosen = Signal(str)

    def __init__(self, task: Task, steps: list[TaskStep], name: Callable[[str], str]):
        super().__init__()
        self.functions = [step.function for step in steps]
        self.steps = FittedSteps()
        for number, step in enumerate(steps, 1):
            self.steps.add_step(number, number, name(step.function), MARKS.get(step.state, ""))
        self.steps.itemClicked.connect(
            lambda item: self.function_chosen.emit(self.functions[self.steps.row(item)]))
        column = QVBoxLayout(self)
        column.setContentsMargins(0, UNIT, 0, 0)
        column.setSpacing(UNIT // 2)
        column.addWidget(_wrapped(QLabel(f"<b>{in_language(task.title)}</b>")))
        column.addWidget(_wrapped(dim(QLabel(task.basis))))
        column.addWidget(self.steps)
        if task.note:
            column.addWidget(_wrapped(dim(QLabel(in_language(task.note)))))
        if task.declares:
            column.addSpacing(UNIT)
            column.addWidget(dim(QLabel(tr("To be declared"))))
            column.addWidget(_wrapped(QLabel("<br>".join(
                in_language(line) for line in task.declares))))
        self.steps.fit()

    def show_chosen(self, function: str | None) -> None:
        row = self.functions.index(function) if function in self.functions else -1
        self.steps.setCurrentRow(row)


class TaskPanel(QWidget):
    function_chosen = Signal(str)

    def __init__(self, plans: QWidget):
        super().__init__()
        self.role = _wrapped(QLabel())
        self.plans = plans
        self.tasks: list[TaskSteps] = []
        self.chosen: str | None = None
        self.shown: tuple | None = None  # what the panel shows, so the same is not built again
        self.column = QVBoxLayout(self)
        self.column.setContentsMargins(0, 0, 0, UNIT)
        self.column.setSpacing(UNIT)
        self.column.addWidget(self.role)
        self.column.addWidget(plans)
        self.column.addWidget(plans.assign_button)  # behind every task there is

    def show_tasks(self, role: str, measured: list[tuple[Task, list[TaskStep]]],
                   name: Callable[[str], str]) -> None:
        """`role` is the title of the role, empty while no task is chosen; `measured` each
        task with functions and how they stand; `name` tells a function by its key."""
        told = (role, tuple((task, tuple(steps), tuple(name(step.function) for step in steps))
                            for task, steps in measured))
        if told == self.shown:
            return
        self.shown = told
        self.role.setText(f"<b>{role}</b>" if role else tr("No task chosen yet."))
        self.role.setEnabled(bool(role))
        for shown in self.tasks:
            shown.setParent(None)
            shown.deleteLater()
        self.tasks = []
        for task, steps in measured:
            shown = TaskSteps(task, steps, name)
            shown.function_chosen.connect(self.function_chosen)
            shown.show_chosen(self.chosen)
            self.column.insertWidget(self.column.count() - 1, shown)
            self.tasks.append(shown)

    def show_chosen(self, function: str | None) -> None:
        """The function set for measuring, by its key."""
        self.chosen = function
        for shown in self.tasks:
            shown.show_chosen(function)
