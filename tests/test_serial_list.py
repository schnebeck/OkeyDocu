# OkeyDocu - tests/test_serial_list.py
# A list of serial numbers is read and compared with the numbers noted on the elements.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import zipfile

from okeydocu.serials.match import DIFFERS, NEW, NOT_IN_TREE, NOT_LISTED, SAME, compare
from okeydocu.serials.sheet import Entry, entries, read_list

BOOK = """<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
 xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<sheets><sheet name="Parts" sheetId="1" r:id="rId1"/></sheets></workbook>"""
LINKS = """<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>"""


def workbook(path, rows):
    """A spreadsheet of inline texts, as some tools write it."""
    cells = "".join(
        f'<row r="{n}">' + "".join(
            f'<c r="{chr(65 + i)}{n}" t="inlineStr"><is><t>{text}</t></is></c>'
            for i, text in enumerate(row) if text) + "</row>"
        for n, row in enumerate(rows, 1))
    sheet = ('<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
             f"<sheetData>{cells}</sheetData></worksheet>")
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("xl/workbook.xml", BOOK)
        archive.writestr("xl/_rels/workbook.xml.rels", LINKS)
        archive.writestr("xl/worksheets/sheet1.xml", sheet)


def test_free_rows_name_a_part_and_end_with_its_number(tmp_path):
    path = tmp_path / "parts.xlsx"
    workbook(path, [["Machine", "", "", "4711"],
                    ["", "Main cabinet +S1", "", "CAB-0001"],
                    ["", "M01", "-10A1", "SN-1001"],
                    ["", "M02", "Terminal", "SN-1002"],
                    ["Version", "", "", "1.2.3"]])
    found = read_list(path)
    assert [(e.designation, e.serial, e.row) for e in found] == [
        ("+S1", "CAB-0001", 2), ("-10A1", "SN-1001", 3)]


def test_a_head_names_the_columns(tmp_path):
    path = tmp_path / "export.csv"
    path.write_text("Name;Order number;Serial number\n=M1+S1-11A1;6ES7 000;SN-2001\n"
                    "-11A2;6ES7 001;SN-2002\n", encoding="utf-8")
    assert [(e.designation, e.serial) for e in read_list(path)] == [
        ("=M1+S1-11A1", "SN-2001"), ("-11A2", "SN-2002")]


def test_rows_without_a_designation_are_no_parts():
    assert entries([["Serial", "list"], ["only text", "SN-9"]]) == []


def test_each_element_says_how_its_number_stands_against_the_list():
    elements = [(1, "=M1+S1-10A1", "SN-1"), (2, "=M1+S1-10A2", ""), (3, "-10A3", "SN-3"),
                (4, "-10A4", "SN-4")]
    listed = [Entry("-10A1", "sn-1", 1), Entry("-10A2", "SN-2", 2), Entry("-10A3", "SN-9", 3),
              Entry("-99A9", "SN-4", 4)]
    found = compare(elements, listed)
    assert [(m.asset_id, m.state) for m in found] == [
        (1, SAME), (2, NEW), (3, DIFFERS), (4, NOT_LISTED), (None, NOT_IN_TREE)]
    assert [m.twice for m in found] == [False, False, False, True, True]
