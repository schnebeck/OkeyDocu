# OkeyDocu - tests/test_task_card.py
# The card of the measuring tasks: role, offer, and what applying it does to the campaign.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import pytest

from okeydocu.campaign import task_catalog
from okeydocu.campaign.areas import NOISE_EMISSION
from okeydocu.l10n import in_language, plural, tr
from okeydocu.ui.task_card import TaskCard

from .workspace_helpers import record

TWO_ROLES = """
roles:
  maker:
    title: Maker
    purpose: Builds it
    scope: {plug: At the plug., fixed: At the terminals.}
  keeper: {title: Keeper}
tasks:
- {key: look, role: maker, title: Look at it, basis: "X 1: 2", area: electrical,
   plan: machine_inspection}
- {key: gone, role: maker, title: Without its plan, area: electrical, plan: no_such_plan}
- {key: listen, role: keeper, title: Listen to it, area: noise_emission,
   functions: [spl_check, spl_power]}
"""


@pytest.fixture
def machine(app):
    return app.db.add_asset(app.db.add_customer("Example Works"), "machine", "Press")


@pytest.fixture
def campaign(window, app, machine):
    created = app.service.create(machine, "Inspection", "Inspector")
    window.campaign.refresh()
    window.campaign.show_campaign(created)
    return created


@pytest.fixture
def two_roles(monkeypatch):
    found = task_catalog.parse_catalogue(TWO_ROLES)
    monkeypatch.setattr(task_catalog, "catalogue", lambda: found)
    return found


def texts(card) -> list[list[str]]:
    """The offer row by row: task, rule, what it brings."""
    grid = card.grid
    return [[grid.itemAtPosition(row, column).widget().text() for column in range(3)]
            for row in range(len(card.boxes))]


def test_one_role_stands_as_a_heading_with_what_it_offers(window, app, campaign):
    card = TaskCard(app, campaign, window.campaign)
    assert card.role_buttons == {}
    assert list(card.boxes) == [task.key for task in task_catalog.catalogue().tasks]
    inspection = app.service.task_plan(task_catalog.catalogue().task("machine_inspection"))
    assert texts(card)[0] == [tr("Inspect the electrical equipment"), "EN 60204-1: 18.1",
                              plural(len(inspection.steps), "{count} step", "{count} steps")]
    assert texts(card)[3][2] == plural(5, "{count} kind of measurement",
                                       "{count} kinds of measurement")
    assert card.chosen() == set()


def test_applying_the_card_brings_plan_and_area(window, app, campaign, monkeypatch):
    def tick(card):
        card.boxes["machine_inspection"].setChecked(True)
        card.boxes["noise_declaration"].setChecked(True)
        return 1

    monkeypatch.setattr(TaskCard, "exec", tick)
    window.campaign.tasks_action.trigger()
    assert [found.task.key for found in app.service.chosen_tasks(campaign)] == [
        "machine_inspection", "noise_declaration"]
    assert window.campaign.plan_list.list.count() == 1
    assert app.service.performs(campaign, NOISE_EMISSION)
    card = TaskCard(app, campaign, window.campaign)
    assert card.chosen() == {"machine_inspection", "noise_declaration"}


def test_leaving_the_card_changes_nothing(window, app, campaign, monkeypatch):
    def tick(card):
        card.boxes["machine_inspection"].setChecked(True)
        return 0

    monkeypatch.setattr(TaskCard, "exec", tick)
    window.campaign.tasks_action.trigger()
    assert app.service.chosen_tasks(campaign) == []


def test_another_role_brings_its_own_tasks(window, app, campaign, two_roles):
    card = TaskCard(app, campaign, window.campaign)
    assert list(card.role_buttons) == ["maker", "keeper"]
    assert card.role_buttons["maker"].isChecked()
    card.boxes["look"].setChecked(True)
    card.role_buttons["keeper"].click()
    assert list(card.boxes) == ["listen"]
    card.boxes["listen"].setChecked(True)
    assert card.chosen() == {"listen"}


def test_a_task_whose_plan_is_missing_cannot_be_taken(window, app, campaign, two_roles):
    card = TaskCard(app, campaign, window.campaign)
    assert card.boxes["look"].isEnabled()
    assert not card.boxes["gone"].isEnabled()
    assert texts(card)[1][2] == tr("test plan missing")


def test_a_task_begun_keeps_its_tick_and_the_role(window, app, campaign, two_roles):
    app.service.choose_tasks(campaign, {"look"})
    block = app.service.chosen_tasks(campaign)[0].block
    app.service.answer_step(block.step_ids[0], "yes")
    card = TaskCard(app, campaign, window.campaign)
    assert card.boxes["look"].isChecked()
    assert not card.boxes["look"].isEnabled()
    assert texts(card)[0][2] == tr("begun")
    assert not card.role_buttons["keeper"].isEnabled()


@pytest.mark.parametrize("stated, told", [("fixed", "At the terminals."),
                                          ("CEE plug", "At the plug."), ("", "")])
def test_the_card_says_where_the_role_measures(window, app, campaign, machine, two_roles,
                                               stated, told):
    app.db.set_asset_features(machine, {"supply_connection": stated})
    card = TaskCard(app, campaign, window.campaign)
    assert card.scope.text() == told
    assert card.scope.isHidden() == (not told)
    assert card.supply.isHidden() == (not told)
    if told:
        assert in_language(stated) in card.supply.text()
    card.role_buttons["keeper"].click()
    assert card.scope.isHidden()  # that role states no beginning


def test_the_tasks_are_chosen_only_while_the_campaign_is_open(window, app, campaign):
    assert window.campaign.tasks_action.isEnabled()
    assert window.campaign.tasks_action in window.campaign.menu_actions()
    record(window, app, campaign)
    app.service.close(campaign)
    window.campaign.show_campaign(campaign)
    assert not window.campaign.tasks_action.isEnabled()
