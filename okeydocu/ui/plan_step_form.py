# OkeyDocu - okeydocu/ui/plan_step_form.py
# The fields of one point of a plan, showing what its kind needs.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from ..campaign.plan import load_instructions
from ..l10n import N_, tr
from ..vocabulary import function_keys
from .common import function_short
from .plan_text_pair import TextPair

KIND_TEXT = {"check": N_("Check question"), "measure": N_("Measurement"), "note": N_("Hint")}
TITLE_LABELS = {"check": N_("Title"), "measure": N_("Title"), "note": N_("Heading")}
TEXT_LABELS = {"check": N_("Explanation"), "note": N_("Text")}


class PlanStepForm(QWidget):
    """Writes into the point it shows, the page around it decides when that is saved. Each
    field stands below its name and takes the full width; the texts of several lines share
    what is left of the height. With a second language each text has a field for it beneath."""

    changed = Signal()

    def __init__(self):
        super().__init__()
        self.step: dict | None = None
        self.code = ""  # the second language the texts are written in, empty with none
        self.instructions = load_instructions()
        self.heading = QLabel()
        font = self.heading.font()
        font.setBold(True)
        self.heading.setFont(font)
        self.title = TextPair()
        self.function = QComboBox()
        for key in sorted(function_keys(), key=function_short):
            self.function.addItem(function_short(key), key)
        self.instruction_state = QLabel()
        self.instruction_state.setWordWrap(True)
        self.question = TextPair(True, placeholder=tr("Empty: the title is the question."))
        self.how = TextPair(True, lines=True, placeholder=tr("One paragraph a line."))
        self.text = TextPair(True)
        self.expected = QComboBox()
        self.expected.addItem(tr("Yes"), "yes")
        self.expected.addItem(tr("No"), "no")
        self.rest = QWidget()  # takes the height where no text of several lines is shown
        self.names: dict[QWidget, QLabel] = {}
        layout = QVBoxLayout(self)
        layout.addWidget(self.heading)
        fields = ((self.title, N_("Title"), 0), (self.function, N_("Measured quantity"), 0),
                  (self.instruction_state, "", 0), (self.question, N_("Question"), 2),
                  (self.how, N_("How it is checked"), 3), (self.text, N_("Text"), 1))
        for field, name, stretch in fields:
            if name:
                self.names[field] = QLabel(tr(name))
                layout.addSpacing(4)
                layout.addWidget(self.names[field])
            layout.addWidget(field, stretch)
        layout.addWidget(self.rest, 1)
        self.names[self.expected] = QLabel(tr("Expected answer"))
        layout.addSpacing(4)
        layout.addWidget(self.names[self.expected])
        # The last row: the answer on the left; the page around the form puts its buttons at
        # the right, level with those of the columns beside it.
        self.foot = QHBoxLayout()
        self.foot.addWidget(self.expected)
        self.foot.addStretch(1)
        layout.addLayout(self.foot)
        self.function.activated.connect(lambda _: self._store())
        self.expected.activated.connect(lambda _: self._store())
        for pair in (self.title, self.question, self.how, self.text):
            pair.edited.connect(self._store)
        self.show_step(None)

    def _set_row(self, field: QWidget, visible: bool, label: str = "") -> None:
        field.setVisible(visible)
        if field in self.names:
            self.names[field].setVisible(visible)
            if label:
                self.names[field].setText(tr(label))

    def show_step(self, step: dict | None) -> None:
        self.step = None  # nothing is stored while the fields are filled
        kind = step.get("kind", "measure") if step else ""
        self.heading.setText(tr(KIND_TEXT.get(kind, N_("Choose or add a point."))))
        self._set_row(self.title, bool(step), TITLE_LABELS.get(kind, ""))
        self._set_row(self.function, kind == "measure")
        self._set_row(self.instruction_state, kind == "measure")
        self._set_row(self.question, kind == "check")
        self._set_row(self.how, kind == "check")
        self._set_row(self.text, kind in TEXT_LABELS, TEXT_LABELS.get(kind, ""))
        self._set_row(self.expected, kind == "check")
        self.rest.setVisible(kind not in TEXT_LABELS)
        if step:
            self.title.show_value(step.get("title", ""), self.code)
            self.function.setCurrentIndex(max(self.function.findData(step.get("function")), 0))
            self.question.show_value(step.get("question", ""), self.code)
            self.how.show_value(step.get("instructions") or [], self.code)
            self.text.show_value(step.get("text", ""), self.code)
            self.expected.setCurrentIndex(max(self.expected.findData(step.get("expected")), 0))
            self._show_instruction()
        self.step = step

    def _show_instruction(self) -> None:
        known = self.function.currentData() in self.instructions
        self.instruction_state.setText(
            tr("Connection diagram and instructions come from the collection.") if known
            else tr("There are no instructions for this measurement yet.")
        )
        placeholder = self.instructions.get(self.function.currentData())
        self.title.set_placeholder(placeholder.title if placeholder else "")

    def _keep(self, key: str, value) -> None:
        """What is empty is not written into the plan."""
        if value:
            self.step[key] = value
        else:
            self.step.pop(key, None)

    def _store(self) -> None:
        if self.step is None:
            return
        kind = self.step.get("kind", "measure")
        self.step["title"] = self.title.value()
        if kind == "measure":
            self.step["function"] = self.function.currentData()
            self._keep("title", self.step["title"])
            self._show_instruction()
        else:
            self.step["text"] = self.text.value()
        if kind == "check":
            self.step["expected"] = self.expected.currentData()
            self._keep("question", self.question.value())
            self._keep("instructions", self.how.value())
        self.changed.emit()

    def set_second(self, code: str) -> None:
        """The second language the texts are written in; empty for none."""
        self.code = code
        self.show_step(self.step)
