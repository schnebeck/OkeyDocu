# OkeyDocu - okeydocu/campaign/task_catalog.py
# The catalogue of measuring tasks: roles, and what each has to measure.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A measuring task says what somebody in a role has to measure, by which rule, and what the
program brings for it: a test plan, or measuring functions in the order of the work. Roles and
tasks are data; the program knows none of them by name. A role is offered once a task names
it, so a field of work enters by its entries in the catalogue alone."""

from __future__ import annotations

from dataclasses import dataclass
from functools import cache
from importlib import resources

import yaml

PLUG, FIXED = "plug", "fixed"


@dataclass(frozen=True)
class Role:
    key: str
    title: str
    purpose: str = ""
    scope: tuple[tuple[str, str], ...] = ()  # by PLUG or FIXED, where the measurements begin

    def scope_for(self, supply: str) -> str:
        return dict(self.scope).get(supply, "")


@dataclass(frozen=True)
class DueFunction:
    function: str
    times: int = 1  # how often the task asks for it
    when: str = ""  # the condition that decides whether it is due


@dataclass(frozen=True)
class Task:
    key: str
    role: str
    title: str
    basis: str = ""
    area: str = ""
    plan: str = ""
    functions: tuple[DueFunction, ...] = ()
    note: str = ""
    declares: tuple[str, ...] = ()


@dataclass(frozen=True)
class Catalogue:
    roles: tuple[Role, ...]
    tasks: tuple[Task, ...]

    def task(self, key: str) -> Task | None:
        return next((task for task in self.tasks if task.key == key), None)

    def role(self, key: str) -> Role | None:
        return next((role for role in self.roles if role.key == key), None)

    def offered_roles(self) -> tuple[Role, ...]:
        """The roles that have a task to offer."""
        named = {task.role for task in self.tasks}
        return tuple(role for role in self.roles if role.key in named)

    def tasks_of(self, role: str) -> tuple[Task, ...]:
        return tuple(task for task in self.tasks if task.role == role)

    def texts(self) -> set[str]:
        """Every text of the catalogue that is told in a language."""
        found: set[str] = set()
        for role in self.roles:
            found |= {role.title, role.purpose, *(text for _, text in role.scope)}
        for task in self.tasks:
            found |= {task.title, task.note, *task.declares}
        return found - {""}


def _due(raw) -> DueFunction:
    if isinstance(raw, str):
        return DueFunction(raw)
    return DueFunction(raw["function"], int(raw.get("times", 1)), raw.get("when", ""))


def parse_catalogue(text: str) -> Catalogue:
    raw = yaml.safe_load(text) or {}
    roles = tuple(
        Role(key, entry["title"], entry.get("purpose", ""),
             tuple((supply, told) for supply, told in (entry.get("scope") or {}).items()))
        for key, entry in (raw.get("roles") or {}).items())
    tasks = tuple(
        Task(entry["key"], entry["role"], entry["title"], entry.get("basis", ""),
             entry.get("area", ""), entry.get("plan", ""),
             tuple(_due(item) for item in entry.get("functions") or ()),
             entry.get("note", ""), tuple(entry.get("declares") or ()))
        for entry in raw.get("tasks") or ())
    return Catalogue(roles, tasks)


@cache
def catalogue() -> Catalogue:
    path = resources.files("okeydocu") / "data" / "tasks.yaml"
    return parse_catalogue(path.read_text(encoding="utf-8"))
