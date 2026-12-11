# OkeyDocu - tests/test_step_list.py
# l10n: de
# The steps of a running test plan: numbered, wrapped below their title, marked once settled.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import pytest

from okeydocu.campaign.plan import parse_plan
from okeydocu.model import Quantity, ResultValue, Verdict
from okeydocu.ui.step_list import DONE, FAILED, SKIPPED, StepList

PLAN = parse_plan("""
key: sight
title: Sichtprüfung
released: true
steps:
  - {key: a, kind: note, title: Vorbereitung, text: Anlage freischalten.}
  - {key: b, kind: check, title: "Abdeckung vorhanden?"}
  - {key: c, kind: check, title: "Schäden sichtbar?", expected: "no"}
  - {key: d, kind: check, title: "Typschild lesbar?"}
  - {key: e, function: rlo, title: "Schutzleiter Motor"}
""")
LONG = "Stromkreise, die die Netztrenneinrichtung nicht abschaltet"


@pytest.fixture
def page(window, app, asset):
    campaign = app.service.create(asset, "T", "Anna", PLAN)
    window.campaign.refresh()
    window.campaign.enter(campaign)
    window.campaign.run_plan(app.service.plan_blocks(campaign)[0])
    return window.guided


def height_of(steps: StepList, row: int) -> int:
    return steps.sizeHintForRow(row)


def test_every_step_shows_its_number(page):
    steps = page.steps
    assert [steps.number(row) for row in range(steps.count())] == [1, 2, 3, 4, 5]
    assert steps.item(1).text() == "2\u2002Abdeckung vorhanden?"


def test_an_open_step_has_no_mark_and_a_settled_one_has(page, app):
    second, third, fourth = app.service.steps(page.campaign_id)[1:4]
    app.service.answer_step(second["id"], "yes")
    app.service.answer_step(third["id"], "yes")
    app.service.skip_step(fourth["id"], "kein Typschild")
    page.reload()
    assert [page.steps.mark(row) for row in range(5)] == ["", DONE, FAILED, SKIPPED, ""]


def test_the_reading_taken_last_decides_the_mark_of_a_measuring_step(page, app, asset):
    step = app.service.steps(page.campaign_id)[4]

    def measure(raw: str, verdict: Verdict) -> str:
        ohms = ResultValue("rlo", "RLO", Quantity.parse(raw), verdict, "", "<1.00Ω")
        app.service.add_measurement(page.campaign_id, "rlo", [ohms], verdict=verdict,
                                    step_id=step["id"], asset_id=asset)
        app.service.finish_step(step["id"])
        page.reload()
        return page.steps.mark(4)

    assert measure("2.50Ω", Verdict.FAILED) == FAILED
    assert measure("0.10Ω", Verdict.PASSED) == DONE


def test_the_step_on_show_is_headed_by_its_number(page):
    assert page.note_page.title.text() == "1\u2002Vorbereitung"
    page.steps.setCurrentRow(1)
    assert page.check_page.question.text() == "2\u2002Abdeckung vorhanden?"
    page.steps.setCurrentRow(4)
    assert "5\u2002Schutzleiter Motor" in page.step_title.text()


def test_a_long_title_takes_more_lines_and_fewer_in_a_wider_list(qtbot):
    steps = StepList()
    qtbot.addWidget(steps)
    steps.add_step(1, 1, "Warnschilder")
    steps.add_step(2, 2, LONG)
    steps.show()
    steps.resize(180, 300)
    short, narrow = height_of(steps, 0), height_of(steps, 1)
    steps.resize(600, 300)
    assert narrow > short
    assert height_of(steps, 1) == short


def laid_out(steps: StepList) -> list[int]:
    """The room the list has given each step on screen: from its top to the top of the
    next one."""
    tops = [steps.visualRect(steps.model().index(row, 0)).top() for row in range(steps.count())]
    return [below - top for top, below in zip(tops, tops[1:])]


def needed(steps: StepList) -> list[int]:
    return [height_of(steps, row) for row in range(steps.count() - 1)]


def filled(qtbot, titles) -> StepList:
    steps = StepList()
    qtbot.addWidget(steps)
    steps.resize(260, 200)
    steps.show()
    qtbot.waitExposed(steps)
    for number, title in enumerate(titles, 1):
        steps.add_step(number, number, title)
    return steps


def test_steps_keep_their_room_when_the_scroll_bar_takes_width(qtbot):
    """Many steps bring the scroll bar, which narrows the titles: one that just fitted on a
    line then needs two, and the list gives it the room."""
    for letters in range(8, 40):
        title = "Kennzeichnung des " + "n" * letters
        steps = filled(qtbot, [title] * 30)
        qtbot.wait(250)
        assert steps.verticalScrollBar().isVisible()
        assert laid_out(steps) == needed(steps), letters


def test_steps_follow_the_width_of_the_list(qtbot):
    steps = filled(qtbot, ["Warnschilder", LONG, "Kennzeichnung des Gehäuses"])
    for width in (180, 600, 140, 261):
        steps.resize(width, 200)
        qtbot.wait(250)
        assert laid_out(steps) == needed(steps), width


def test_steps_keep_a_third_of_a_line_apart(qtbot):
    steps = StepList()
    qtbot.addWidget(steps)
    steps.add_step(1, 1, "Warnschilder")
    steps.resize(300, 300)
    line = steps.fontMetrics().height()
    assert 0 < height_of(steps, 0) - line <= round(line / 3) + 1
