# OkeyDocu - okeydocu/reporting/checklists.py
# A check list worked through at several elements, gathered as one sheet with a column each.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The same test plan assigned at several elements, such as one per emergency stop, asks the
same questions at each. A sheet sets them side by side: a row per step, a column per element
and the remarks of a row together at its end. A note of the plan opens a section of its own,
so a plan can hold a check list and a matrix one under the other. A plan without a question
is no check list and gets no sheet."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from ..campaign.plan import plan_name
from ..l10n import in_language
from ..model import Verdict

PASSED, FAILED, NOT_APPLICABLE, OPEN = "passed", "failed", "n/a", ""


@dataclass
class Home:
    asset_id: int | None
    label: str  # short, for the head of its column
    name: str


@dataclass
class Row:
    number: int
    title: str
    marks: list[str] = field(default_factory=list)  # one per home
    notes: list[str] = field(default_factory=list)  # one per home


@dataclass
class Section:
    title: str  # of the note that opens it; empty for the steps before the first note
    text: str = ""
    rows: list[Row] = field(default_factory=list)


@dataclass
class Sheet:
    title: str
    homes: list[Home] = field(default_factory=list)
    sections: list[Section] = field(default_factory=list)


def short(identifier: str, name: str) -> str:
    """The last part of a reference designation, such as -S1 of =M1+S1-S1; a designation with
    a slash keeps all of it, the name stands in for a missing one."""
    if not identifier:
        return name
    if "/" in identifier:
        return identifier
    parts = [part for part in re.split(r"(?=[=+-])", identifier) if part]
    return parts[-1] if parts else identifier


def _mark(service, campaign_id: int, row, kind: str) -> tuple[str, str]:
    """What a step came to at its element, and its remark."""
    if row["status"] == "skipped":
        return NOT_APPLICABLE, row["note"]
    if kind == "check":
        answer, note = service.step_answer(row["id"])
        if not answer:
            return OPEN, note
        expected = service.plan_step(row).expected
        return (PASSED if answer == expected else FAILED), note
    verdicts = {m["verdict"] for m in service.measurements(campaign_id, row["id"])}
    if not verdicts:
        return OPEN, row["note"]
    return (FAILED if Verdict.FAILED.value in verdicts else PASSED), ""


def sheets(service, campaign_id: int) -> list[Sheet]:
    """A sheet for every check list, in the order the plans were assigned."""
    rows = {row["id"]: row for row in service.steps(campaign_id)}
    by_title: dict[str, list] = {}
    for block in service.plan_blocks(campaign_id):
        by_title.setdefault(block.title, []).append(block)
    found = []
    for title, blocks in by_title.items():
        steps = [[(rows[i], service.plan_step(rows[i])) for i in block.step_ids]
                 for block in blocks]
        if not any(step.kind == "check" for step in (s for _, s in steps[0])):
            continue
        sheet = Sheet(plan_name(steps[0][0][1], title))  # as the answers name it
        for block in steps:
            first, step = block[0]
            home = service.step_home(first, step)
            asset = service.db.asset(home) if home is not None else None
            name = asset["name"] if asset else ""
            sheet.homes.append(Home(home, short(asset["identifier"] or "", name) if asset
                                    else "", name))
        section = Section("")
        sheet.sections.append(section)
        for index, (_, step) in enumerate(steps[0]):
            if step.kind == "note":
                section = Section(in_language(step.title), in_language(step.text))
                sheet.sections.append(section)
                continue
            line = Row(index + 1, in_language(step.title))  # numbered as screen and report do
            for block in steps:
                row, kind = (block[index][0], block[index][1].kind) if index < len(block) \
                    else (None, "")
                mark, note = _mark(service, campaign_id, row, kind) if row else (OPEN, "")
                line.marks.append(mark)
                line.notes.append(note)
            section.rows.append(line)
        sheet.sections = [part for part in sheet.sections if part.rows]
        found.append(sheet)
    return found
