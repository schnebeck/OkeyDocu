# OkeyDocu - okeydocu/reporting/components.py
# The component list of a report: type and serial or lot number of each part, by assembly.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Which parts are fitted to the machine that was tested, with what serial number. A part is
listed when it names a safety function or is of a kind the block names; the parts stand under
the assembly they sit in, which is the element right below the installation. A serial number
two parts carry is marked on both, since a part was then likely read or typed wrongly."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

from ..l10n import N_, tr
from .nodes import Heading, Node, Table

SAFETY_FUNCTION, SOURCE, LOT, SUBSTITUTES = ("safety_function", "number_taken_from", "lot",
                                             "permitted_substitutes")
HEADERS = (N_("Identifier"), N_("Designation"), N_("Type"), N_("Serial / lot"),
           N_("Number from"), N_("Remark"))


@dataclass
class Part:
    asset_id: int
    identifier: str
    name: str
    type: str
    serial: str
    lot: str
    source: str
    remarks: list[str] = field(default_factory=list)


@dataclass
class Group:
    title: str
    parts: list[Part] = field(default_factory=list)


def component_groups(db, root_id: int, kinds: frozenset[str] = frozenset()) -> list[Group]:
    """The listed parts below the installation, by assembly and in the order of the tree."""
    root = db.asset(root_id)
    below: dict[int | None, list] = {}
    for row in db.assets(root["customer_id"]):
        below.setdefault(row["parent_id"], []).append(row)
    lists = db.choice_lists()
    chosen = lists.get("number_source")

    def part(row) -> Part | None:
        values = db.asset_features(row["id"])
        if not values.get(SAFETY_FUNCTION) and row["kind"] not in kinds:
            return None
        maker = row["manufacturer"] or ""
        named = maker and not row["name"].startswith(maker)
        source = values.get(SOURCE, "")
        return Part(row["id"], row["identifier"] or "", row["name"],
                    f"{maker if named else ''} {row['type'] or ''}".strip(),
                    row["serial_no"] or "", values.get(LOT, ""),
                    chosen.shown(source) if chosen is not None else source,
                    [text for text in (values.get(SUBSTITUTES), row["comment"]) if text])

    def collect(row, group: Group) -> None:
        for child in below.get(row["id"], ()):
            found = part(child)
            if found is not None:
                group.parts.append(found)
            collect(child, group)

    loose = Group(f"{root['identifier'] or ''} {root['name']}".strip())
    groups = []
    for child in below.get(root_id, ()):
        found = part(child)
        if found is not None:
            loose.parts.append(found)
        group = Group(f"{child['identifier'] or ''} {child['name']}".strip())
        collect(child, group)
        groups.append(group)
    groups = [group for group in [*groups, loose] if group.parts]
    _mark_twins([part for group in groups for part in group.parts])
    return groups


def _mark_twins(parts: list[Part]) -> None:
    counted = Counter(part.serial for part in parts if part.serial)
    for part in parts:
        if counted[part.serial] > 1:
            twins = [other.identifier or other.name for other in parts
                     if other.serial == part.serial and other is not part]
            part.remarks.append(tr("! same serial number as {twins}").format(
                twins=", ".join(twins)))


def twins(groups: list[Group]) -> int:
    """How many parts carry a serial number another part carries too."""
    counted = Counter(part.serial for group in groups for part in group.parts if part.serial)
    return sum(count for count in counted.values() if count > 1)


def component_nodes(block: dict, values: dict) -> list[Node]:
    """A heading per assembly over a table of its parts; nothing where no part is listed."""
    listed = values.get("_components")  # a sample context without an installation has none
    groups = listed(frozenset(block.get("kinds") or ())) if listed else []
    level = int(block.get("level", 3))
    nodes: list[Node] = []
    for group in groups:
        nodes.append(Heading(group.title, level))
        rows = [[part.identifier, part.name, part.type,
                 part.serial or (tr("Lot {lot}").format(lot=part.lot) if part.lot else ""),
                 part.source, "; ".join(part.remarks)] for part in group.parts]
        nodes.append(Table([tr(text) for text in HEADERS], rows, stretch=len(HEADERS) - 1,
                           grid="components"))
    return nodes
