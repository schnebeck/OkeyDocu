# OkeyDocu - okeydocu/ui/plan_editor_plans.py
# The plans of the plan editor: adding, naming, copying and deleting one.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import yaml
from PySide6.QtWidgets import QMessageBox

from ..l10n import tr
from .plan_editor_points import new_key


class PlanEditorPlans:
    """A plan is stored as it is written; a copy and a plan begun here start as drafts."""

    def _write(self, data: dict) -> None:
        body = yaml.safe_dump(data, allow_unicode=True, sort_keys=False)
        self.app.db.save_plan(data["key"], data["title"], body)

    def new_plan(self) -> None:
        self.save()
        data = {"key": new_key("plan"), "title": tr("New test plan"), "released": False,
                "steps": []}
        self._write(data)
        self.refresh(data["key"])
        self.rename_plan()

    def rename_plan(self) -> None:
        # The name ready to be typed over; it is saved like every other change.
        if self.data is not None:
            self.title.setFocus()
            self.title.selectAll()

    def copy_plan(self) -> None:
        self.save()
        title = tr("{title} (copy)", title=self.data["title"])
        data = {**self.data, "key": new_key("plan"), "title": title, "released": False}
        self._write(data)
        self.refresh(data["key"])

    def delete_plan(self) -> None:
        answer = QMessageBox.question(
            self, tr("Delete test plan"),
            tr("Delete \u201c{title}\u201d? Campaigns keep their copy of the points.",
               title=self.data["title"]),
        )
        if answer == QMessageBox.StandardButton.Yes:
            self._saving.stop()
            self.app.db.delete_plan(self.data["key"])
            self.data = None
            self.refresh()
