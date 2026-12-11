# OkeyDocu - tests/test_machine_site_plan.py
# l10n: de
# The shipped plan for what is settled where a machine stands, apart from its inspection.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from okeydocu.campaign.plan import load_plans
from okeydocu.l10n import speaking

SITE_ONLY = {"surroundings", "operating_area_doors", "public_access"}


def plan(key: str = "machine_tests_site"):
    return next(plan for plan in load_plans() if plan.key == key)


def test_the_plan_is_a_draft_of_questions():
    found = plan()
    assert not found.released
    assert found.steps and all(step.kind == "check" and step.question for step in found.steps)


def test_every_question_names_its_clause_and_says_how_it_is_checked():
    for step in plan().steps:
        assert step.text.startswith("EN 60204-1, ")
        assert step.instructions and all(step.instructions)


def test_it_begins_with_the_supply_and_the_connection_to_it():
    keys = [step.key for step in plan().steps]
    assert keys[:4] == ["site_supply", "site_short_circuit", "site_supply_impedance",
                        "site_connection"]
    assert SITE_ONLY <= set(keys)


def test_no_step_has_the_title_or_the_key_of_another():
    steps = plan().steps
    assert len({step.key for step in steps}) == len(steps)
    assert len({step.title for step in steps}) == len(steps)


def test_the_inspection_before_delivery_asks_nothing_of_the_place():
    inspection = plan("machine_inspection").steps
    assert not SITE_ONLY & {step.key for step in inspection}
    told = " ".join(" ".join((step.question, *step.instructions)) for step in inspection)
    assert "on site" not in told and "Look around the machine" not in told


def test_both_plans_share_no_question():
    asked = {step.question for step in plan().steps}
    assert not asked & {step.question for step in plan("machine_inspection").steps}


def test_the_plan_is_told_in_german():
    with speaking("de"):
        found = plan()
    assert found.title == "Maschine – Besichtigung am Aufstellungsort"
    assert found.steps[0].title == "Netz am Aufstellungsort"
    assert "Fachen" in found.steps[0].question
