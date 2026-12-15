# l10n: de
# OkeyDocu - tests/test_page_turn.py
# A page break turns the pages that follow upright or across.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import io
import re

import pytest

from okeydocu.reporting.nodes import Heading, PageTurn, Paragraph, Table
from okeydocu.reporting.pdf import render_pdf
from okeydocu.reporting.pdf_document import Room, orientations, starts_turned
from okeydocu.reporting.template_loading import TemplateError, parse_template

UPRIGHT, ACROSS = "[ 0 0 595.2756 841.8898 ]", "[ 0 0 841.8898 595.2756 ]"


def pages(nodes) -> list[str]:
    target = io.BytesIO()
    render_pdf(nodes, target)
    return re.findall(rb"/MediaBox (\[[^]]*\])", target.getvalue())


def test_the_first_page_stays_upright_and_the_rest_goes_across():
    nodes = [Heading("Kopf", 1), Paragraph("Seite eins"), PageTurn("landscape"),
             Table(["A", "B"], [["1", "breit"]]), PageTurn(""), Paragraph("noch quer")]
    assert [found.decode() for found in pages(nodes)] == [UPRIGHT, ACROSS, ACROSS]


def test_a_break_ahead_of_all_text_turns_the_first_page():
    nodes = [PageTurn("landscape"), Paragraph("quer")]
    assert starts_turned(nodes) == "landscape"
    assert [found.decode() for found in pages(nodes)] == [ACROSS]
    assert orientations([Paragraph("a"), PageTurn("landscape"), Paragraph("b")]) == [
        "portrait", "landscape", "landscape"]


def test_across_a_table_gets_the_room_of_the_long_side():
    assert Room("landscape").usable > Room("portrait").usable * 1.4


def test_a_template_names_only_known_orientations():
    with pytest.raises(TemplateError):
        parse_template("blocks:\n  - {type: page_break, orientation: schief}\n")
    assert parse_template("blocks:\n  - {type: page_break, orientation: landscape}\n")
