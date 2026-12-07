# OkeyDocu - tests/test_task_panel.py
# The section of the measuring task: role, plans by their task, functions as numbered steps.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from datetime import datetime

import pytest

from okeydocu import testprojects
from okeydocu.devices import registry
from okeydocu.l10n import tr
from okeydocu.model import Quantity, ResultValue, Verdict
from okeydocu.ui import step_list
from okeydocu.ui.step_list import MARK, NUMBER, TITLE
from okeydocu.vocabulary import function_label

NOISE = ["spl_check", "spl_background", "spl_workplace", "spl_power_background", "spl_power"]


@pytest.fixture(autouse=True)
def own_drivers(monkeypatch):
    """The instruments a test project registers leave with the test."""
    registry.available_drivers()
    monkeypatch.setattr(registry, "_DRIVERS", dict(registry._DRIVERS))


@pytest.fixture
def page(window):
    return window.campaign


@pytest.fixture
def campaign(page, app):
    machine = app.db.add_asset(app.db.add_customer("Example Works"), "machine", "Press")
    created = app.service.create(machine, "Inspection", "Inspector")
    page.refresh()
    page.show_campaign(created)
    return created


@pytest.fixture
def noise(page, app):
    """The noise project: a sound level meter read by eye, its task chosen, a series begun."""
    testprojects.prepare(app, "pce")
    created = app.service.campaigns()[0]["id"]
    page.refresh()
    page.show_campaign(created)
    return created


def read(app, campaign, function: str) -> None:
    found = ResultValue("l_cal", "l_cal", Quantity.parse("94.0"), Verdict.NOT_EVALUATED, "", "")
    app.service.add_measurement(campaign, function, [found], datetime(2026, 3, 2, 9))


def marks(shown) -> list[str]:
    return [shown.steps.item(row).data(MARK) for row in range(shown.steps.count())]


def test_the_task_stands_first_and_says_that_none_is_chosen(page, campaign):
    assert page.side.sections[0] is page.task_section
    assert page.task_section.isVisible() and page.tasks_button.isVisible()
    assert page.task_panel.role.text() == tr("No task chosen yet.")
    assert page.task_panel.tasks == []
    assert page.plan_list.list.isHidden() and page.plan_list.run_button.isHidden()
    assert page.plan_list.assign_button.isVisible()


def test_the_button_at_the_heading_opens_the_card(page, campaign, monkeypatch):
    opened = []
    monkeypatch.setattr("okeydocu.ui.campaign_tasks.TaskCard.exec",
                        lambda card: opened.append(card) or 0)
    page.tasks_button.click()
    assert len(opened) == 1


def test_a_plan_stands_by_the_task_that_brought_it(page, app, campaign):
    app.service.choose_tasks(campaign, {"machine_inspection"})
    page.show_campaign(campaign)
    assert page.task_panel.role.text() == f"<b>{tr('Manufacturer')}</b>"
    item = page.plan_list.list.item(0)
    block = app.service.plan_blocks(campaign)[0]
    assert item.text().splitlines()[0] == tr("Inspect the electrical equipment")
    assert item.text().splitlines()[1].startswith("EN 60204-1: 18.1")
    assert item.toolTip() == block.title
    assert page.plan_list.list.isVisible() and page.plan_list.run_button.isVisible()
    assert page.plan_list.list.height() >= page.plan_list.list.sizeHintForRow(0)


def test_the_list_of_plans_ends_where_its_last_plan_ends(page, app, campaign, qtbot):
    for plan in app.service.plans()[:3]:
        app.service.assign_plan(campaign, plan)
    page.show_campaign(campaign)
    rows = page.plan_list.list
    for width in (1500, 1150):  # names wrap differently, the list follows
        page.window().resize(width, 900)
        qtbot.wait(50)
        last = rows.visualItemRect(rows.item(rows.count() - 1))
        assert last.top() > 0
        assert rows.height() == last.bottom() + 1 + 2 * rows.frameWidth()


def test_a_plan_assigned_by_itself_keeps_its_own_name(page, app, campaign):
    plan = app.service.plans()[0]
    app.service.assign_plan(campaign, plan)
    page.show_campaign(campaign)
    assert page.plan_list.list.item(0).text().splitlines()[0] == plan.label
    assert page.task_panel.role.text() == tr("No task chosen yet.")


def test_a_measured_task_lists_its_functions_as_numbered_steps(page, app, campaign):
    app.service.choose_tasks(campaign, {"noise_declaration"})
    page.show_campaign(campaign)
    shown = page.task_panel.tasks[0]
    steps = shown.steps
    assert shown.functions == NOISE
    assert [steps.item(row).data(NUMBER) for row in range(5)] == [1, 2, 3, 4, 5]
    # No instrument booked guides through them: the vocabulary names the functions.
    assert [steps.item(row).data(TITLE) for row in range(5)] == [
        function_label(function) for function in NOISE]
    assert marks(shown) == [step_list.ACTIVE, "", "", "", ""]
    assert steps.height() == sum(steps.sizeHintForRow(row) for row in range(5))
    assert page.task_panel.column.itemAt(page.task_panel.column.count() - 1).widget() \
        is page.plan_list.assign_button


def test_the_marks_follow_what_was_measured(page, app, campaign):
    app.service.choose_tasks(campaign, {"noise_declaration"})
    page.show_campaign(campaign)
    read(app, campaign, "spl_check")
    read(app, campaign, "spl_background")
    page._data_changed()
    assert marks(page.task_panel.tasks[0])[:3] == ["", step_list.DONE, step_list.ACTIVE]
    read(app, campaign, "spl_check")
    page._data_changed()
    assert marks(page.task_panel.tasks[0])[0] == step_list.DONE


def test_the_choice_of_the_measure_row_carries_the_numbers(page, noise):
    choice = page.free.starter.choice
    assert [choice.itemData(index) for index in range(choice.count())] == NOISE
    assert [choice.itemText(index).split("\u2002")[0] for index in range(choice.count())] == [
        "1", "2", "3", "4", "5"]
    steps = page.task_panel.tasks[0].steps
    # The instrument's guide names the functions, in the list as in the choice.
    assert [f"{row + 1}\u2002{steps.item(row).data(TITLE)}" for row in range(5)] == [
        choice.itemText(index) for index in range(5)]


def test_a_step_sets_its_function_and_the_function_set_marks_its_step(page, noise):
    shown = page.task_panel.tasks[0]
    choice = page.free.starter.choice
    assert shown.steps.currentRow() == choice.currentIndex()
    shown.steps.itemClicked.emit(shown.steps.item(2))
    assert choice.currentData() == "spl_workplace"
    choice.setCurrentIndex(choice.findData("spl_power"))
    assert shown.steps.currentRow() == 4


def test_what_is_not_due_carries_the_dash(page, noise):
    # The project's levels at the workplace stay below 80 dB(A): no sound power is due.
    assert marks(page.task_panel.tasks[0]) == [
        step_list.ACTIVE, step_list.DONE, step_list.DONE, step_list.SKIPPED, step_list.SKIPPED]


def test_an_ended_campaign_shows_its_task_without_the_choice(page, app, campaign):
    app.service.choose_tasks(campaign, {"machine_inspection"})
    block = app.service.plan_blocks(campaign)[0]
    app.service.end_plan(block, "Not inspected")
    app.service.close(campaign)
    page.show_campaign(campaign)
    assert page.task_section.isVisible()
    assert page.tasks_button.isHidden() and page.plan_list.assign_button.isHidden()
    assert page.plan_list.list.count() == 1
