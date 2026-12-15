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

from ..campaign.plan_language import pick
from ..l10n import available, current, tr
from .plan_editor_points import new_key
from .plan_text_pair import written


class PlanEditorPlans:
    """A plan is stored as it is written; a copy and a plan begun here start as drafts."""

    def _write(self, data: dict) -> None:
        body = yaml.safe_dump(data, allow_unicode=True, sort_keys=False)
        self.app.db.save_plan(data["key"], pick(data["title"]), body)

    def new_plan(self) -> None:
        self.save()
        data = {"key": new_key("plan"), "title": tr("New test plan"), "released": False,
                "steps": []}
        self._write(data)
        self.refresh(data["key"])
        self.rename_plan()

    def _offer_languages(self) -> None:
        """Every other language can be the second one; a plan that gives texts in one
        brings it along."""
        self.second.blockSignals(True)
        while self.second.count() > 1:
            self.second.removeItem(1)
        for code, name in available().items():
            if code != current():
                self.second.addItem(name, code)
        given = written(self.data)
        self.second.setCurrentIndex(max(self.second.findData(given[0]), 0) if given else 0)
        self.second.blockSignals(False)
        self.form.set_second(self.second.currentData())

    def _show_second(self) -> None:
        code = self.second.currentData()
        self.form.set_second(code)
        if self.data is not None:
            self.title.show_value(self.data["title"], code)

    def rename_plan(self) -> None:
        # The name ready to be typed over; it is saved like every other change.
        if self.data is not None:
            self.title.first.setFocus()
            self.title.first.selectAll()

    def copy_plan(self) -> None:
        self.save()
        title = tr("{title} (copy)", title=pick(self.data["title"]))
        data = {**self.data, "key": new_key("plan"), "title": title, "released": False}
        self._write(data)
        self.refresh(data["key"])

    def delete_plan(self) -> None:
        answer = QMessageBox.question(
            self, tr("Delete test plan"),
            tr("Delete \u201c{title}\u201d? Campaigns keep their copy of the points.",
               title=pick(self.data["title"])),
        )
        if answer == QMessageBox.StandardButton.Yes:
            self._saving.stop()
            self.app.db.delete_plan(self.data["key"])
            self.data = None
            self.refresh()
