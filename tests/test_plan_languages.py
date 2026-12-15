# l10n: de
# OkeyDocu - tests/test_plan_languages.py
# Plan texts given per language: the program shows its language, a protocol its own.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from okeydocu.campaign.plan import parse_plan
from okeydocu.l10n import speaking
from okeydocu.reporting.context import build_context
from okeydocu.reporting.nodes import Heading, Table, plain
from okeydocu.reporting.template import resolve
from okeydocu.ui.plan_step_form import PlanStepForm

STOP = """
key: stop
released: true
title: {en: E-stop, de: Not-Halt}
steps:
  - key: a
    kind: check
    title: {en: Marked, de: Gekennzeichnet}
    question: {en: "Is the E-stop marked?", de: "Ist der Not-Halt gekennzeichnet?"}
    instructions: {en: [Look at the label.], de: [Auf das Schild sehen.]}
  - {key: b, kind: check, title: Erreichbar}
"""


def test_a_step_shows_the_current_language_and_keeps_all():
    with speaking("de"):
        step = parse_plan(STOP).steps[0]
    assert (step.title, step.question) == ("Gekennzeichnet", "Ist der Not-Halt gekennzeichnet?")
    assert step.instructions == ("Auf das Schild sehen.",)
    assert step.languages["title"] == {"en": "Marked", "de": "Gekennzeichnet"}
    assert step.languages["plan"] == {"en": "E-stop", "de": "Not-Halt"}


def test_a_language_not_given_falls_back_to_the_source():
    with speaking("es"):
        plan = parse_plan(STOP)
    assert (plan.title, plan.steps[0].title, plan.steps[1].title) == \
        ("E-stop", "Marked", "Erreichbar")


def _answered(app):
    db, service = app.db, app.service
    root = db.add_asset(db.add_customer("Muster AG"), "machine", "Presse")
    campaign = service.create(root, "Abnahme", "Prüfer")
    with speaking("de"):
        service.assign_plan(campaign, parse_plan(STOP))
        for step in service.steps(campaign):
            service.answer_step(step["id"], "yes")
    return campaign


def test_an_english_protocol_names_plan_and_questions_in_english(app):
    campaign = _answered(app)
    template = {"blocks": [{"type": "checklists"}, {"type": "structure"}]}
    with speaking("en"):
        nodes = resolve(template, build_context(app.service, campaign))
    headings = [plain(node.text) for node in nodes if isinstance(node, Heading)]
    assert "E-stop" in headings and "Not-Halt" not in headings
    sheet = next(node for node in nodes if isinstance(node, Table))
    assert [row[1] for row in sheet.rows] == ["Marked", "Erreichbar"]
    with speaking("en"):
        context = build_context(app.service, campaign)
    questions = [r.quantity.raw for step in context["steps"] for m in step.measurements
                 for r in m.data.results if r.key == "question"]
    assert questions == ["Is the E-stop marked?", "Erreichbar"]


def test_the_form_writes_a_second_language_beside_the_first(qtbot):
    form = PlanStepForm()
    qtbot.addWidget(form)
    step = {"key": "a", "kind": "check", "title": "Gekennzeichnet"}
    with speaking("de"):
        form.set_second("en")
        form.show_step(step)
        assert form.title.second.isVisibleTo(form)
        form.title.second.setText("Marked")
        form.title.second.textEdited.emit("Marked")
        assert step["title"] == {"de": "Gekennzeichnet", "en": "Marked"}
        form.title.second.setText("")
        form.title.second.textEdited.emit("")
        assert step["title"] == "Gekennzeichnet"
