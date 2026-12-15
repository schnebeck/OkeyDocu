# OkeyDocu - okeydocu/ui/plan_editor.py
# Creating, correcting and trying out measuring plans.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import yaml
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ..campaign.plan import load_instructions, parse_plan
from ..campaign.plan_language import pick
from ..l10n import in_language, tr
from .board import GutterSplitter
from .common import ROW_ID, AppContext
from .footer_bar import FooterBar
from .list_rename import rename_from_list
from .plan_editor_plans import PlanEditorPlans
from .plan_editor_points import PlanEditorPoints
from .plan_step_form import PlanStepForm
from .plan_text_pair import TextPair
from .plan_test_run import PlanTestRun
from .steady_text import SteadyText
from .template_editor import TemplateEditor

SAVE_DELAY_MS = 300


class PlanEditorPage(PlanEditorPlans, PlanEditorPoints, QWidget):
    """Every change is saved by itself. Campaigns keep the copy they got, so nothing can break."""

    def __init__(self, app: AppContext):
        super().__init__()
        self.app = app
        self.data: dict | None = None
        self.test_runs: list[PlanTestRun] = []
        self.instructions = load_instructions()
        self._saving = QTimer(self, singleShot=True, interval=SAVE_DELAY_MS)
        self._saving.timeout.connect(self.save)

        self.plans = QListWidget()
        self.plans.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.plans.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.plans.setItemDelegate(SteadyText(self.plans))
        self.plans.currentRowChanged.connect(lambda _: self._plan_chosen())
        # The name is a field of the plan; the list leads to it.
        rename_from_list(self.plans, self.rename_plan,
                         tr("Double-click or F2 renames the test plan."))
        self.new_button = QPushButton(tr("New"))
        self.copy_button = QPushButton(tr("Copy"))
        self.delete_button = QPushButton(tr("Delete …"))
        self.new_button.clicked.connect(self.new_plan)
        self.copy_button.clicked.connect(self.copy_plan)
        self.delete_button.clicked.connect(self.delete_plan)
        plan_buttons = QHBoxLayout()
        for button in (self.new_button, self.copy_button, self.delete_button):
            plan_buttons.addWidget(button)
        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.addWidget(self.plans, 1)
        left_layout.addLayout(plan_buttons)
        templates = QPushButton(tr("Campaign templates …"))
        templates.clicked.connect(lambda: TemplateEditor(self.app, self).exec())
        left_layout.addWidget(templates)

        self.title = TextPair(placeholder=tr("Name of the test plan"))
        self.title.edited.connect(self._edited)
        self.released = QCheckBox(tr("Released"))
        self.released.toggled.connect(self._edited)
        self.second = QComboBox()
        self.second.addItem(tr("One language"), "")
        self.second.activated.connect(lambda _: self._show_second())
        head = QHBoxLayout()
        head.addWidget(self.title, 1)
        head.addWidget(self.second, 0, Qt.AlignmentFlag.AlignTop)
        head.addWidget(self.released, 0, Qt.AlignmentFlag.AlignTop)
        self.steps = QListWidget()
        self.steps.setItemDelegate(SteadyText(self.steps))
        self.steps.currentRowChanged.connect(lambda _: self._step_chosen())
        adders = QHBoxLayout()
        adding = ((tr("+ Check question"), "check"), (tr("+ Measurement"), "measure"),
                  (tr("+ Hint"), "note"))
        for text, kind in adding:
            button = QPushButton(text)
            button.clicked.connect(lambda _, chosen=kind: self.add_step(chosen))
            adders.addWidget(button)
        self.up_button = QPushButton("↑")
        self.down_button = QPushButton("↓")
        self.remove_button = QPushButton(tr("Remove"))
        self.up_button.clicked.connect(lambda: self.move_step(-1))
        self.down_button.clicked.connect(lambda: self.move_step(1))
        self.remove_button.clicked.connect(self.remove_step)
        for button in (self.up_button, self.down_button, self.remove_button):
            adders.addWidget(button)
        middle = QWidget()
        middle_layout = QVBoxLayout(middle)
        middle_layout.addLayout(head)
        middle_layout.addWidget(self.steps, 1)
        middle_layout.addLayout(adders)

        self.form = PlanStepForm()
        self.form.changed.connect(self._step_edited)
        self.run_button = QPushButton(tr("Test run …"))
        self.run_button.clicked.connect(self.test_run)
        self.state = QLabel()
        self.form.foot.addWidget(self.state)
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.addWidget(self.form)
        self.form.layout().setContentsMargins(0, 0, 0, 0)

        splitter = GutterSplitter(objectName="plan-editor")
        for widget in (left, middle, right):
            splitter.addWidget(widget)
        splitter.setStretchFactor(1, 1)
        splitter.setStretchFactor(2, 1)
        splitter.setSizes([230, 440, 500])
        layout = QVBoxLayout(self)
        layout.addWidget(splitter)
        # The fields end where the window's row of buttons ends: it keeps the margin there.
        inside = left_layout.contentsMargins()  # of a widget within another, as the page is
        for inner in (layout, right_layout):
            inner.setContentsMargins(inside.left(), inside.top(), 0, inside.bottom())
        self.refresh()

    def fill_footer(self, footer: FooterBar) -> None:
        """The test run stands before Close."""
        footer.add(self.run_button)

    def place_footer(self, footer: FooterBar) -> None:
        """The buttons of the window stand in the last row of the form, so every button of
        the page is in one row."""
        self.form.foot.addWidget(footer)

    # Plans ---------------------------------------------------------------

    def refresh(self, select: str | None = None) -> None:
        keep = select or (self.data or {}).get("key")
        self.plans.blockSignals(True)
        self.plans.clear()
        for row in self.app.db.plans():
            item = QListWidgetItem(in_language(row["title"]))
            item.setData(ROW_ID, row["key"])
            self.plans.addItem(item)
            if row["key"] == keep:
                self.plans.setCurrentItem(item)
        if self.plans.currentRow() < 0 and self.plans.count():
            self.plans.setCurrentRow(0)
        self.plans.blockSignals(False)
        self._plan_chosen()

    def _plan_chosen(self) -> None:
        self.save()
        item = self.plans.currentItem()
        row = None
        if item is not None:
            row = next(r for r in self.app.db.plans() if r["key"] == item.data(ROW_ID))
        self.data = yaml.safe_load(row["body"]) if row else None
        self.title.blockSignals(True)
        self.released.blockSignals(True)
        self._offer_languages()
        # A shipped plan keeps its title in the source language; it is shown in this one.
        self.title.show_value(self.data["title"] if self.data else "", self.second.currentData())
        self.released.setChecked(bool(self.data and self.data.get("released")))
        self.title.blockSignals(False)
        self.released.blockSignals(False)
        for widget in (self.title, self.second, self.released, self.steps, self.copy_button,
                       self.delete_button):
            widget.setEnabled(self.data is not None)
        self.state.setText("")
        self._fill_steps(0)

    # Saving --------------------------------------------------------------

    def _edited(self) -> None:
        if self.data is not None:
            self.data["title"] = self.title.value() or tr("Untitled")
            self.data["released"] = self.released.isChecked()
            self.state.setText(tr("Saving …"))
            self._saving.start()

    def save(self) -> None:
        if self.data is not None and self._saving.isActive():
            self._saving.stop()
            self._write(self.data)
            self.state.setText(tr("Saved"))
            item = self.plans.currentItem()
            if item is not None and item.data(ROW_ID) == self.data["key"]:
                item.setText(in_language(pick(self.data["title"])))

    def hideEvent(self, event) -> None:
        self.save()
        super().hideEvent(event)

    def test_run(self) -> None:
        """Runs on a throwaway database with a simulated instrument."""
        self.save()
        body = yaml.safe_dump(self.data, allow_unicode=True, sort_keys=False)
        run = PlanTestRun(parse_plan(body))
        self.test_runs.append(run)
        run.show()
