# OkeyDocu - okeydocu/ui/task_choice.py
# The measuring tasks a campaign is to start with, as a row of its start dialog.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The row says in a few words what is chosen, the role and how many tasks, and its button
opens the card of the tasks for the installation the campaign is to have. Nothing is brought
yet: the keys wait for the campaign to be created."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QWidget

from ..campaign import task_catalog
from ..l10n import in_language, plural, tr
from .task_card import TaskCard


class TaskChoice(QWidget):
    changed = Signal()

    def __init__(self, app):
        super().__init__()
        self.app = app
        self.asset_id: int | None = None
        self.keys: set[str] = set()
        self.told = QLabel()
        self.button = QPushButton(tr("Choose \u2026"))
        self.button.clicked.connect(self.choose)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(self.told, 1)
        row.addWidget(self.button)
        self._tell()

    @staticmethod
    def offered() -> bool:
        """Whether the catalogue has anything to choose from."""
        return bool(task_catalog.catalogue().offered_roles())

    def set_asset(self, asset_id: int | None) -> None:
        self.asset_id = asset_id

    def clear(self) -> None:
        self.keys = set()
        self._tell()

    def plans(self) -> set[str]:
        """The keys of the plans the tasks chosen bring."""
        found = task_catalog.catalogue()
        return {task.plan for task in found.tasks if task.key in self.keys and task.plan}

    def choose(self) -> None:
        card = TaskCard(self.app, None, self, asset_id=self.asset_id, picked=self.keys)
        if card.exec():
            self.keys = card.chosen()
            self._tell()
            self.changed.emit()

    def _tell(self) -> None:
        found = task_catalog.catalogue()
        first = next((task for task in found.tasks if task.key in self.keys), None)
        if first is None:
            self.told.setText(tr("no task chosen"))
            return
        count = plural(len(self.keys), "{count} task", "{count} tasks")
        self.told.setText(f"{in_language(found.role(first.role).title)}: {count}")
