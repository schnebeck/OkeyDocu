# OkeyDocu - okeydocu/ui/task_card.py
# The card on which the measuring tasks of a campaign are chosen.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The card names the role and lists what the catalogue offers for it: each task with the
rule that asks for it and with what it brings. Where the catalogue offers one role only there
is nothing to ask, and the role stands as a heading. A campaign measures in one role: taking
another leaves the tasks of the first. A task something was measured for cannot be unticked,
and the role stays while there is one. Where the role states where its measurements begin,
the card says so for the way the object of the campaign is supplied."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QButtonGroup, QCheckBox, QGridLayout, QHBoxLayout, QLabel, \
    QPushButton, QVBoxLayout, QWidget

from ..campaign import task_catalog
from ..campaign.measuring_place import SUPPLY_CONNECTION
from ..campaign.task_catalog import FIXED, PLUG, Role, Task
from ..l10n import in_language, plural, tr
from .board import UNIT
from .dashboard_card import dim
from .overlay import Overlay


class TaskCard(Overlay):
    def __init__(self, app, campaign_id: int | None, parent=None, asset_id: int | None = None,
                 picked: set[str] | None = None):
        """For a campaign, which states its object and what is chosen and begun; or, before
        there is one, for the object it will have and what is `picked` for it so far."""
        super().__init__(tr("Measuring task"), parent, width=760)
        self.app = app
        found = task_catalog.catalogue()
        self.roles = found.offered_roles()
        chosen = app.service.chosen_tasks(campaign_id) if campaign_id is not None else []
        self.asset_id = asset_id if campaign_id is None \
            else app.service.campaign(campaign_id)["asset_id"]
        self.picked = {task.task.key for task in chosen} | set(picked or ())
        self.begun = {task.task.key for task in chosen
                      if app.service.task_begun(campaign_id, task)}
        first = next((task for task in found.tasks if task.key in self.picked), None)
        self.role = first.role if first else (self.roles[0].key if self.roles else "")
        self.boxes: dict[str, QCheckBox] = {}
        self.role_buttons: dict[str, QPushButton] = {}
        self.supply = QLabel()
        self.scope = dim(QLabel())
        self.scope.setWordWrap(True)
        self.offer = QWidget()
        self.grid = QGridLayout(self.offer)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setHorizontalSpacing(4 * UNIT)
        self.grid.setColumnStretch(0, 1)
        self.ok_button.setText(tr("Apply"))
        self._build_roles()
        self.body.addWidget(self.supply)
        self.body.addWidget(self.scope)
        self.body.addWidget(QLabel(f"<b>{tr('What the program offers for it')}</b>"))
        self.body.addWidget(self.offer)
        self._show_role()

    def _build_roles(self) -> None:
        if len(self.roles) == 1:
            role = self.roles[0]
            line = QHBoxLayout()
            line.addWidget(QLabel(f"<b>{in_language(role.title)}</b>"))
            line.addWidget(dim(QLabel(in_language(role.purpose))), 1)
            self.body.addLayout(line)
            return
        self.body.addWidget(QLabel(f"<b>{tr('In which role is measured?')}</b>"))
        group = QButtonGroup(self)
        row = QHBoxLayout()
        for role in self.roles:
            button = QPushButton("\n".join(
                in_language(text) for text in (role.title, role.purpose) if text))
            button.setCheckable(True)
            button.setChecked(role.key == self.role)
            button.setEnabled(not self.begun)  # the role stays while something rests on it
            button.clicked.connect(lambda _=False, key=role.key: self._take_role(key))
            group.addButton(button)
            row.addWidget(button)
            self.role_buttons[role.key] = button
        self.body.addLayout(row)

    def _take_role(self, key: str) -> None:
        self.role = key
        self._show_role()

    def _role(self) -> Role | None:
        return task_catalog.catalogue().role(self.role)

    def _show_role(self) -> None:
        self._show_scope()
        while self.grid.count():
            self.grid.takeAt(0).widget().deleteLater()
        self.boxes = {}
        for row, task in enumerate(task_catalog.catalogue().tasks_of(self.role)):
            brings = self._brings(task)
            box = QCheckBox(in_language(task.title))
            box.setChecked(task.key in self.picked)
            box.setEnabled(bool(brings) and task.key not in self.begun)
            self.boxes[task.key] = box
            self.grid.addWidget(box, row, 0)
            self.grid.addWidget(dim(QLabel(task.basis)), row, 1)
            extent = tr("begun") if task.key in self.begun else brings or tr("test plan missing")
            self.grid.addWidget(dim(QLabel(extent)), row, 2, Qt.AlignmentFlag.AlignRight)

    def _brings(self, task: Task) -> str:
        """What ticking the task brings, in a word; nothing where it cannot be brought."""
        if task.functions:
            return plural(len(task.functions), "{count} kind of measurement",
                          "{count} kinds of measurement")
        plan = self.app.service.task_plan(task)
        if plan is None:
            return ""
        return plural(len(plan.steps), "{count} step", "{count} steps")

    def _show_scope(self) -> None:
        """How the object is supplied, and where the role's measurements begin with that."""
        role = self._role()
        asset = self.app.db.asset(self.asset_id) if self.asset_id is not None else None
        stated = self.app.db.asset_features(self.asset_id).get(SUPPLY_CONNECTION, "").strip() \
            if asset is not None else ""
        told = role.scope_for(FIXED if stated.lower() == FIXED else PLUG) \
            if role is not None and stated else ""
        self.supply.setText(f"{asset['name']}: <b>{in_language(stated)}</b>" if asset else "")
        self.scope.setText(in_language(told))
        self.supply.setVisible(bool(told))
        self.scope.setVisible(bool(told))

    def chosen(self) -> set[str]:
        return {key for key, box in self.boxes.items() if box.isChecked()}
