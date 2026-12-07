# OkeyDocu - tests/test_task_choice.py
# Measuring tasks chosen in the start dialog, and the role said in the status bar.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import pytest
from PySide6.QtCore import QTimer

from okeydocu.campaign.areas import NOISE_EMISSION
from okeydocu.campaign.measuring_place import SUPPLY_CONNECTION
from okeydocu.l10n import plural, tr
from okeydocu.ui.campaign_dialog import CampaignDialog
from okeydocu.ui.task_card import TaskCard


@pytest.fixture
def machine(app):
    app.service.seed_plans()
    return app.db.add_asset(app.db.add_customer("Example Works"), "machine", "Press")


def ticking(monkeypatch, *keys: str, answer: int = 1) -> None:
    """The card ticks the tasks named and is applied, or left."""
    def tick(card):
        for key in keys:
            card.boxes[key].setChecked(True)
        return answer

    monkeypatch.setattr(TaskCard, "exec", tick)


def dialog_of(window, app) -> CampaignDialog:
    page = window.campaign
    return CampaignDialog(app, page, plans=page.guided.plans)


def start(window, monkeypatch, prepare) -> int:
    """Starts a campaign by hand from the dialog as `prepare` leaves it."""
    def fill(dialog):
        prepare(dialog)
        dialog.source.setCurrentIndex(dialog.source.findData(None))
        return 1

    monkeypatch.setattr(CampaignDialog, "exec", fill)
    window.campaign.new_campaign()
    return window.campaign.campaign_id


def test_the_row_tells_role_and_count_and_the_plan_steps_back(window, app, machine,
                                                               monkeypatch):
    dialog = dialog_of(window, app)
    assert dialog.tasks.told.text() == tr("no task chosen")
    assert dialog.plan.currentData() is not None  # a plan is suggested
    ticking(monkeypatch, "machine_inspection", "noise_declaration")
    dialog.tasks.button.click()
    assert dialog.tasks.keys == {"machine_inspection", "noise_declaration"}
    count = plural(2, "{count} task", "{count} tasks")
    assert dialog.tasks.told.text() == f"{tr('Manufacturer')}: {count}"
    assert dialog.plan.currentData() is None


def test_leaving_the_card_keeps_the_row_and_the_plan(window, app, machine, monkeypatch):
    dialog = dialog_of(window, app)
    suggested = dialog.plan.currentData()
    ticking(monkeypatch, "machine_inspection", answer=0)
    dialog.tasks.button.click()
    assert dialog.tasks.keys == set()
    assert dialog.plan.currentData() is suggested


def test_the_card_opens_again_with_what_was_picked(window, app, machine, monkeypatch):
    dialog = dialog_of(window, app)
    dialog.tasks.keys = {"machine_functions"}
    seen = []
    monkeypatch.setattr(TaskCard, "exec", lambda card: seen.append(card.chosen()) or 0)
    dialog.tasks.button.click()
    assert seen == [{"machine_functions"}]


def test_the_card_tells_the_scope_for_the_installation_chosen(window, app, machine):
    app.db.set_asset_features(machine, {SUPPLY_CONNECTION: "fixed"})
    card = TaskCard(app, None, window.campaign, asset_id=machine)
    assert "Press" in card.supply.text()
    assert tr("Measured from the supply terminals of the machine. The connection at the place "
              "of use is the installer's (DIN VDE 0100-600).") == card.scope.text()


def test_the_card_stands_over_the_dialog_and_gives_it_back(window, app, machine, qtbot):
    window.show()
    dialog = dialog_of(window, app)
    dialog._open()

    def apply():
        card = window.findChild(TaskCard)
        assert not dialog.isEnabled()  # the dialog steps back behind the card
        card.boxes["noise_declaration"].setChecked(True)
        card.ok_button.click()

    QTimer.singleShot(100, apply)
    dialog.tasks.button.click()
    assert dialog.tasks.keys == {"noise_declaration"}
    assert dialog.isEnabled()
    dialog._close()


def test_a_campaign_starts_with_its_tasks(window, app, machine, monkeypatch):
    ticking(monkeypatch, "machine_inspection", "noise_declaration")
    created = start(window, monkeypatch, lambda dialog: dialog.tasks.button.click())
    assert [found.task.key for found in app.service.chosen_tasks(created)] == [
        "machine_inspection", "noise_declaration"]
    assert window.campaign.plan_list.list.count() == 1
    assert app.service.performs(created, NOISE_EMISSION)


def test_a_plan_its_task_brings_is_assigned_once(window, app, machine, monkeypatch):
    ticking(monkeypatch, "machine_inspection")

    def prepare(dialog):
        dialog.tasks.button.click()
        plans = [dialog.plan.itemData(index) for index in range(dialog.plan.count())]
        same = next(plan for plan in plans if plan and plan.key == "machine_inspection")
        dialog.plan.setCurrentIndex(dialog.plan.findData(same))
        assert dialog.chosen_plan() is None

    created = start(window, monkeypatch, prepare)
    assert len(app.service.plan_blocks(created)) == 1


def test_a_campaign_template_takes_the_tasks_away(window, app, machine, monkeypatch):
    dialog = dialog_of(window, app)
    dialog.tasks.keys = {"machine_inspection"}
    dialog._offer_own_work(False)
    assert dialog.tasks.keys == set()
    assert not dialog.tasks.isEnabled()
    assert dialog.tasks.told.text() == tr("no task chosen")
    dialog._offer_own_work(True)
    assert dialog.tasks.isEnabled()


def test_the_status_bar_says_the_role_once_a_task_is_chosen(window, app, machine):
    page = window.campaign
    created = app.service.create(machine, "Inspection", "Inspector")
    page.refresh()
    page.show_campaign(created)
    assert page.role_state.said == ""
    assert page.role_state.isHidden()
    app.service.choose_tasks(created, {"machine_functions", "noise_declaration"})
    page.show_campaign(created)
    assert page.role_state.said == tr("Role: {role}", role=tr("Manufacturer"))
    assert page.role_state.toolTip().splitlines() == [
        tr("Test the functions"), tr("Determine the noise declaration")]
    assert window.segments.shown().index(page.role_state) == 1
