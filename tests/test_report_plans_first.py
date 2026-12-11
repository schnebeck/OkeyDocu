# OkeyDocu - tests/test_report_plans_first.py
# l10n: de
# A report ordered by measured quantity states the test plans first, then the readings.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from datetime import datetime

import pytest

from okeydocu.campaign.plan import parse_plan
from okeydocu.model import Quantity, ResultValue, Verdict
from okeydocu.reporting.context import build_context
from okeydocu.reporting.language import speaking
from okeydocu.reporting.nodes import Fields, Footnoted, Heading, Paragraph, plain
from okeydocu.reporting.template import resolve

SIGHT = parse_plan("""
key: sight
title: Besichtigung
released: true
steps:
  - {key: a, kind: check, title: "Typschild vorhanden?"}
  - {key: b, kind: check, title: "Drehfeld gekennzeichnet?"}
  - {key: c, kind: check, title: "Schaltplan vorhanden?"}
""")
TEST = parse_plan("""
key: test
title: Messungen
released: true
steps:
  - {key: a, function: rlo, title: "Schutzleiter Motor"}
  - {key: b, function: riso, title: "Isolation Motor"}
""")
EARLY = datetime(2026, 3, 9, 8, 0)


@pytest.fixture
def campaign(app, asset):
    """A reading without a plan taken first, then two plans: one asks, one measures."""
    service = app.service
    campaign = service.create(asset, "Prüfung", "Anna Beispiel", SIGHT)
    volts = ResultValue("u", "U", Quantity.parse("230V"), Verdict.PASSED)
    service.add_measurement(campaign, "u", [volts], EARLY, Verdict.PASSED, asset_id=asset)
    service.assign_plan(campaign, TEST)
    first, second, third, low, high = service.steps(campaign)
    service.answer_step(first["id"], "yes")
    service.skip_step(second["id"], "kein Drehstrom")
    ohms = ResultValue("rlo", "RLO", Quantity.parse("0.10Ω"), Verdict.PASSED, "", "<1.00Ω")
    service.add_measurement(campaign, "rlo", [ohms], verdict=Verdict.PASSED, step_id=low["id"],
                            asset_id=asset)
    service.finish_step(low["id"])
    return campaign


def nodes_of(app, campaign, order):
    with speaking("de"):
        block = {"type": "structure", "order": order}
        return resolve({"blocks": [block]}, build_context(app.service, campaign))


def headings(nodes):
    return [(plain(node.text), node.level) for node in nodes if isinstance(node, Heading)]


@pytest.mark.parametrize("order", ("function_time", "function"))
def test_the_plans_stand_before_the_measured_quantities(app, campaign, order):
    found = [text for text, level in headings(nodes_of(app, campaign, order)) if level == 2]
    assert found == ["Besichtigung", "Messungen", "U – Spannung",
                     "RLO – Schutzleiterwiderstand"]


def test_a_plan_says_what_it_left_out_and_what_it_lacks(app, campaign):
    nodes = nodes_of(app, campaign, "function_time")
    assert headings(nodes)[:5] == [
        ("Besichtigung", 2), ("Ausgelassene Prüffragen mit Begründung", 3),
        ("Nicht gemessen", 3), ("Messungen", 2), ("Nicht gemessen", 3)]
    lists = [node.rows for node in nodes if isinstance(node, Fields)]
    assert [("2 Drehfeld gekennzeichnet?", "kein Drehstrom")] in lists
    assert [("3 Schaltplan vorhanden?", "ohne Angabe eines Grundes")] in lists
    assert [("2 Isolation Motor", "ohne Angabe eines Grundes")] in lists
    said = [node.text for node in nodes if isinstance(node, Paragraph)]
    assert "Der Messwert von 1 Messschritt steht unten bei seiner Messgröße." in said


def test_answers_and_readings_go_by_the_number_of_their_step(app, campaign):
    third = app.service.steps(campaign)[2]
    app.service.answer_step(third["id"], "no", "fehlt")
    nodes = nodes_of(app, campaign, "function_time")
    answers = next(node.body for node in nodes if isinstance(node, Footnoted))
    assert [row[0] for row in answers.rows] == ["1", "3"]
    lists = [node.rows for node in nodes if isinstance(node, Fields)]
    assert any(("Prüfpunkt", "1 Schutzleiter Motor") in rows for rows in lists)


def test_ordered_by_place_a_plan_stands_at_its_element_with_what_it_left_open(app, campaign):
    found = headings(nodes_of(app, campaign, "place"))
    at = found.index(("Besichtigung", 3))
    assert found[at + 1:at + 3] == [("Ausgelassene Prüffragen mit Begründung", 3),
                                    ("Nicht gemessen", 3)]
    assert found[:2] == [("Messungen", 2), ("Nicht gemessen", 3)]  # it has no answer anywhere
    assert [text for text, level in found if level == 2][1:] == [found[2][0]]  # the element


def test_ordered_by_place_the_answers_carry_the_numbers_of_their_steps(app, campaign):
    service = app.service
    third = service.steps(campaign)[2]
    service.answer_step(third["id"], "yes")
    nodes = nodes_of(app, campaign, "place")
    at = next(index for index, node in enumerate(nodes)
              if isinstance(node, Heading) and plain(node.text) == "Besichtigung")
    table = next(node for node in nodes[at:] if isinstance(node, Footnoted)).body
    assert [row[0] for row in table.rows] == ["1", "3"]


def test_in_the_compact_layout_what_a_plan_left_open_names_the_plan(app, campaign):
    with speaking("de"):
        block = {"type": "structure", "order": "place", "layout": "compact"}
        found = headings(resolve({"blocks": [block]}, build_context(app.service, campaign)))
    assert ("Besichtigung: Ausgelassene Prüffragen mit Begründung", 3) in found
    assert found[-1][1] == 3  # nothing of a plan follows the elements
