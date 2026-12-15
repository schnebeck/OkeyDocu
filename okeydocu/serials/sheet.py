# OkeyDocu - okeydocu/serials/sheet.py
# Reads a list of serial numbers, as a spreadsheet or as CSV, into reference designations.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Serial numbers come as an export of the engineering tool or as a list kept by the maker:
a table with a head naming its columns, or free rows that name a part and end with its
number. Both are read: a column headed as a serial number and one headed as a designation
win; without them, a row counts when one of its cells holds a reference designation, such
as -10A1 or "Main cabinet +S1", and its last cell another text, the number. A spreadsheet
is read from its first sheet, with the standard library only."""

from __future__ import annotations

import csv
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree

MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RELATIONS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
MOST_ROWS = 20_000  # a list of a machine's parts is far shorter; more is no such list
DESIGNATION = re.compile(r"(?:^|\s)([=+-][A-Za-z0-9][A-Za-z0-9.:/_+=-]*)")
SERIAL_HEADS = ("serial", "serien", "s/n", "sn")
NAME_HEADS = ("bmk", "kennzeichen", "kennung", "designation", "identifier", "name")
SHORTEST_SERIAL = 4


@dataclass
class Entry:
    designation: str
    serial: str
    row: int  # in the sheet, counted from one


def _column(reference: str) -> int:
    """The column of a cell reference such as C17, counted from zero."""
    number = 0
    for letter in re.match(r"[A-Z]+", reference).group():
        number = number * 26 + ord(letter) - 64
    return number - 1


def _first_sheet(archive: zipfile.ZipFile) -> str:
    book = ElementTree.fromstring(archive.read("xl/workbook.xml"))
    sheet = book.find(f"{MAIN}sheets/{MAIN}sheet")
    links = ElementTree.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
    wanted = sheet.get(f"{RELATIONS}id") if sheet is not None else None
    for link in links:
        if link.get("Id") == wanted:
            target = link.get("Target").lstrip("/")
            return target if target.startswith("xl/") else f"xl/{target}"
    return "xl/worksheets/sheet1.xml"


def xlsx_rows(path: Path) -> list[list[str]]:
    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
        shared = []
        if "xl/sharedStrings.xml" in names:
            for item in ElementTree.fromstring(archive.read("xl/sharedStrings.xml")):
                shared.append("".join(text.text or "" for text in item.iter(f"{MAIN}t")))
        sheet = ElementTree.fromstring(archive.read(_first_sheet(archive)))
    rows = []
    for row in sheet.iter(f"{MAIN}row"):
        if len(rows) >= MOST_ROWS:
            break
        cells: dict[int, str] = {}
        for cell in row.iter(f"{MAIN}c"):
            kind, value = cell.get("t"), cell.find(f"{MAIN}v")
            if kind == "inlineStr":
                text = "".join(part.text or "" for part in cell.iter(f"{MAIN}t"))
            elif value is None or value.text is None:
                continue
            else:
                text = shared[int(value.text)] if kind == "s" else value.text
            cells[_column(cell.get("r", "A"))] = text.strip()
        rows.append([cells.get(index, "") for index in range(max(cells, default=-1) + 1)])
    return rows


def csv_rows(path: Path) -> list[list[str]]:
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    try:
        dialect = csv.Sniffer().sniff(text[:4096], delimiters=";,\t")
    except csv.Error:
        dialect = csv.excel
    rows = []
    for row in csv.reader(text.splitlines(), dialect):
        if len(rows) >= MOST_ROWS:
            break
        rows.append([cell.strip() for cell in row])
    return rows


def _headed(rows: list[list[str]]) -> tuple[int, int, int] | None:
    """The row of the head and the columns of designation and serial number, if a head
    names both."""
    for number, row in enumerate(rows[:20]):
        lowered = [cell.casefold() for cell in row]
        serial = next((i for i, cell in enumerate(lowered)
                       if any(cell.startswith(head) for head in SERIAL_HEADS)), None)
        name = next((i for i, cell in enumerate(lowered) if i != serial
                     and any(cell.startswith(head) for head in NAME_HEADS)), None)
        if serial is not None and name is not None:
            return number, name, serial
    return None


def entries(rows: list[list[str]]) -> list[Entry]:
    """The parts the list names with a number, in its order."""
    found = []
    head = _headed(rows)
    for number, row in enumerate(rows, 1):
        if head is not None:
            at, name, serial = head
            if number - 1 <= at or max(name, serial) >= len(row):
                continue
            mark = DESIGNATION.findall(row[name])
            found.append(Entry(mark[-1] if mark else row[name], row[serial], number))
            continue
        filled = [cell for cell in row if cell]
        if len(filled) < 2 or len(filled[-1]) < SHORTEST_SERIAL:
            continue
        marks = [mark for cell in filled[:-1] for mark in DESIGNATION.findall(cell)]
        if marks:
            found.append(Entry(marks[-1], filled[-1], number))
    return [entry for entry in found if entry.designation and entry.serial]


def read_list(path: Path) -> list[Entry]:
    rows = xlsx_rows(path) if path.suffix.casefold() in (".xlsx", ".xlsm") else csv_rows(path)
    return entries(rows)
