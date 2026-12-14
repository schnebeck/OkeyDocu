# l10n: de
# OkeyDocu - tests/test_checklists.py
# The same check list at several elements stands side by side, a column per element.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from okeydocu.campaign.plan import parse_plan
from okeydocu.reporting.checklists import short
from okeydocu.reporting.context import build_context
from okeydocu.reporting.nodes import Heading, Paragraph, Table, plain
from okeydocu.reporting.template import resolve

STOP = """
key: stop
released: true
title: Not-Halt
steps:
  - {key: a, kind: check, title: Gekennzeichnet}
  - {key: b, kind: check, title: Erreichbar}
  - {key: n, kind: note, title: Abschaltmatrix, text: Jede Zeile gegen jeden Not-Halt.}
  - {key: c, kind: check, title: Antrieb steht}
"""


def campaign_with_two_stops(app):
    db, service = app.db, app.service
    customer = db.add_customer("Muster AG")
    root = db.add_asset(customer, "machine", "Presse", identifier="=M1")
    left = db.add_asset(customer, "emergency_stop", "Not-Halt links", parent_id=root,
                        identifier="=M1+P1-S1")
    right = db.add_asset(customer, "emergency_stop", "Not-Halt rechts", parent_id=root,
                         identifier="=M1+P1-S2")
    campaign = service.create(root, "Abnahme", "Prüfer")
    for home in (left, right):
        key = service.assign_plan(campaign, parse_plan(STOP))
        block = next(found for found in service.plan_blocks(campaign) if found.key == key)
        service.move_list(campaign, block, root, home)
    first, second = service.plan_blocks(campaign)
    for step_id in first.step_ids:
        service.answer_step(step_id, "yes", "Schild neu" if step_id == first.step_ids[0] else "")
    service.answer_step(second.step_ids[0], "yes", "Schild neu")
    service.answer_step(second.step_ids[1], "no", "verstellt")
    service.skip_step(second.step_ids[3], "Antrieb fehlt")
    return campaign


def test_each_element_gets_a_column_and_a_note_opens_a_section(app):
    campaign = campaign_with_two_stops(app)
    template = {"blocks": [{"type": "checklists"}, {"type": "structure"}]}
    nodes = resolve(template, build_context(app.service, campaign))
    headings = [plain(node.text) for node in nodes if isinstance(node, Heading)]
    assert headings[:2] == ["Not-Halt", "Abschaltmatrix"]
    first, matrix = [node for node in nodes if isinstance(node, Table)][:2]
    assert first.headers == ["Nr.", "Prüfpunkt", "-S1", "-S2", "Bemerkung"]
    assert first.rows == [["1", "Gekennzeichnet", "i. O.", "i. O.", "alle: Schild neu"],
                          ["2", "Erreichbar", "i. O.", "n. i. O.", "-S2: verstellt"]]
    assert matrix.rows == [["4", "Antrieb steht", "i. O.", "entf.", "-S2: Antrieb fehlt"]]
    assert any(isinstance(node, Paragraph) and "Not-Halt links" in node.text for node in nodes)
    # The structure says no answer again.
    assert "Not-Halt" not in headings[2:]


def test_without_the_block_the_answers_stay_in_the_structure(app):
    campaign = campaign_with_two_stops(app)
    nodes = resolve({"blocks": [{"type": "structure"}]}, build_context(app.service, campaign))
    assert any(isinstance(node, Heading) and plain(node.text) == "Not-Halt" for node in nodes)


def test_a_designation_is_shortened_to_its_last_part():
    assert short("=M1+P1-S1", "x") == "-S1"
    assert short("+P1/-10A1", "x") == "+P1/-10A1"
    assert short("", "Not-Halt") == "Not-Halt"
