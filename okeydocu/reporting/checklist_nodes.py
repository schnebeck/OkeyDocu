# OkeyDocu - okeydocu/reporting/checklist_nodes.py
# Check lists side by side in the report: a table per section, a column per element.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A report with check lists side by side says each answer once: the measurements by structure
leave out the answers and the questions left out of every plan a sheet shows. The summary
still counts them, so a failed answer stays a defect of the report."""

from __future__ import annotations

from dataclasses import replace

from ..l10n import N_, tr
from ..model import SIGHT_CHECK_FUNCTION
from .checklists import FAILED, NOT_APPLICABLE, PASSED, Sheet
from .nodes import Heading, Node, Paragraph, Table

MARKS = {PASSED: N_("pass"), FAILED: N_("fail"), NOT_APPLICABLE: N_("n/a")}
NUMBER, STEP, RESULT, REMARK = N_("No."), N_("Inspection point"), N_("Result"), N_("Remark")
EVERYWHERE = N_("all")
COLUMNS = N_("Columns: {names}")
MOST_COLUMNS = 6  # elements in one table before the next table takes the rest


def remark(labels: list[str], notes: list[str]) -> str:
    """The remarks of a row; one said at every element stands once, for all."""
    if len(labels) == 1:
        return notes[0]
    said: dict[str, list[str]] = {}
    for label, note in zip(labels, notes):
        if note:
            said.setdefault(note, []).append(label)
    return "; ".join(
        f"{tr(EVERYWHERE) if len(where) == len(labels) else ', '.join(where)}: {note}"
        for note, where in said.items())


def sheet_nodes(sheet: Sheet, level: int, most: int) -> list[Node]:
    nodes: list[Node] = [Heading(sheet.title, level)]
    labels = [home.label for home in sheet.homes]
    named = [f"{home.label} {home.name}" for home in sheet.homes if home.name != home.label]
    if len(labels) > 1 and named:
        nodes.append(Paragraph(tr(COLUMNS).format(names="; ".join(named))))
    for section in sheet.sections:
        if section.title:
            nodes.append(Heading(section.title, level + 1))
        if section.text:
            nodes.append(Paragraph(section.text))
        for start in range(0, len(labels), most):
            part = range(start, min(start + most, len(labels)))
            heads = [labels[i] for i in part] if len(labels) > 1 else [tr(RESULT)]
            rows = [[str(row.number), row.title, *(tr(MARKS[row.marks[i]]) if row.marks[i]
                                                   else "" for i in part),
                     remark([labels[i] for i in part], [row.notes[i] for i in part])]
                    for row in section.rows]
            nodes.append(Table([tr(NUMBER), tr(STEP), *heads, tr(REMARK)], rows,
                               stretch=len(heads) + 2, grid="checklists"))
    return nodes


def checklist_nodes(block: dict, values: dict) -> list[Node]:
    gathered = values.get("_sheets")  # a sample context without a campaign has none
    level = int(block.get("level", 2))
    most = max(1, int(block.get("columns", MOST_COLUMNS)))
    return [node for sheet in (gathered() if gathered else [])
            for node in sheet_nodes(sheet, level, most)]


def without_sheets(values: dict) -> dict:
    """The values the measurements by structure take where check lists stand side by side."""
    gathered = values.get("_sheets")
    if not gathered:
        return values
    shown = {sheet.title for sheet in gathered()}
    kept, withheld = [], set()
    for step in values.get("steps", ()):
        if step.plan in shown and (step.function == SIGHT_CHECK_FUNCTION or step.question):
            withheld.update(id(m) for m in step.measurements)
        else:
            kept.append(step)
    if values.get("structure") is None:  # a preview takes everything at the installation
        return {**values, "steps": kept}
    levels = [replace(level, measurements=[m for m in level.measurements
                                           if id(m) not in withheld])
              for level in values["structure"]]
    return {**values, "steps": kept, "structure": [level for level in levels
                                                   if level.measurements]}
