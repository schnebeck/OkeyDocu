# OkeyDocu - tests/test_list_places.py
# The test plans of a campaign stand below the element their entries are booked at.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from datetime import datetime

import pytest
from PySide6.QtCore import QMimeData, QPointF

from okeydocu.campaign.plan import parse_plan
from okeydocu.model import Quantity, ResultValue, Verdict
from okeydocu.store import CampaignClosed
from okeydocu.ui.common import ROW_ID
from okeydocu.ui.structure_drop import LIST
from okeydocu.ui.structure_tree import StructureTree

CHECKS = """
key: checks
released: true
title: Function checks
steps:
  - {key: a, kind: check, title: "Stop works?"}
  - {key: b, kind: check, title: "Guard closes?"}
  - {key: c, function: rlo}
"""


@pytest.fixture
def case(app):
    customer = app.db.add_customer("Sample Ltd")
    press = app.db.add_asset(customer, "machine", "Press")
    cabinet = app.db.add_asset(customer, "distribution_board", "Cabinet", parent_id=press)
    campaign = app.service.create(press, "Check", "Tester", parse_plan(CHECKS))
    return {"press": press, "cabinet": cabinet, "campaign": campaign}


def listed(app, campaign) -> list[tuple[int, int]]:
    return [(found.asset_id, found.count) for found in app.service.lists_at(campaign)]


def block_of(app, campaign):
    return app.service.plan_blocks(campaign)[0]


def test_a_plan_lies_at_the_installation_and_its_answers_are_booked_there(app, case):
    assert listed(app, case["campaign"]) == [(case["press"], 0)]
    app.service.answer_step(block_of(app, case["campaign"]).step_ids[0], "yes")
    assert listed(app, case["campaign"]) == [(case["press"], 1)]
    assert app.service.unplaced_measurements(case["campaign"]) == []


def test_a_plan_is_listed_wherever_it_has_entries(app, case):
    block = block_of(app, case["campaign"])
    value = ResultValue("rlo", "RLO", Quantity.parse("0.1\u03a9"), Verdict.PASSED, "", "")
    app.service.add_measurement(case["campaign"], "rlo", [value], datetime(2026, 5, 4, 9),
                                Verdict.PASSED, step_id=block.step_ids[2],
                                asset_id=case["cabinet"])
    assert listed(app, case["campaign"]) == [(case["press"], 0), (case["cabinet"], 1)]
    assert app.service.list_entries(block, case["press"]) == []
    assert len(app.service.list_entries(block, case["cabinet"])) == 1


def test_moving_a_plan_takes_its_entries_and_what_is_answered_later(app, case):
    campaign = case["campaign"]
    block = block_of(app, campaign)
    app.service.answer_step(block.step_ids[0], "yes")
    app.service.move_list(campaign, block, case["press"], case["cabinet"])
    assert listed(app, campaign) == [(case["cabinet"], 1)]
    app.service.answer_step(block.step_ids[1], "no")
    assert listed(app, campaign) == [(case["cabinet"], 2)]
    places = {row["location"] for row in app.service.measurements(campaign)}
    assert len(places) == 1 and "Cabinet" in places.pop()


def test_the_plan_of_an_ended_campaign_stays_where_it_is(app, case):
    campaign = case["campaign"]
    block = block_of(app, campaign)
    for step_id in block.step_ids[:2]:
        app.service.answer_step(step_id, "yes")
    app.service.skip_step(block.step_ids[2], "not needed")
    app.service.close(campaign)
    with pytest.raises(CampaignClosed):
        app.service.move_list(campaign, block, case["press"], case["cabinet"])
    assert listed(app, campaign) == [(case["press"], 2)]


# In the tree -----------------------------------------------------------------


class Dropped:
    """A drop that comes from the tree itself, at the middle of one of its items."""

    def __init__(self, tree, item):
        self.tree, self.point = tree, QPointF(tree.visualItemRect(item).center())

    def position(self):
        return self.point

    def source(self):
        return self.tree

    def mimeData(self):
        return QMimeData()

    def setDropAction(self, action) -> None:
        pass

    def accept(self) -> None:
        pass

    def ignore(self) -> None:
        pass


@pytest.fixture
def page(window, app, case):
    app.service.answer_step(block_of(app, case["campaign"]).step_ids[0], "yes")
    window.campaign.refresh()
    window.campaign.show_campaign(case["campaign"])
    return window.campaign


def rows_below(tree, asset_id):
    item = tree.items[asset_id]
    return [item.child(i) for i in range(item.childCount())
            if item.child(i).data(0, ROW_ID) == LIST]


def test_the_plan_stands_below_the_installation_after_its_elements(page, case):
    tree = page.structure
    press = tree.items[case["press"]]
    last = press.child(press.childCount() - 1)
    assert last.data(0, ROW_ID) == LIST
    assert (last.text(0), last.text(1)) == ("Function checks", "1")
    assert press.child(0).data(0, ROW_ID) == case["cabinet"]
    assert rows_below(tree, case["cabinet"]) == []


def test_choosing_the_plan_shows_what_it_has_there(page, app, case):
    value = ResultValue("riso", "RISO", Quantity.parse("2M\u03a9"), Verdict.PASSED, "", "")
    app.service.add_measurement(case["campaign"], "riso", [value], datetime(2026, 5, 4, 9),
                                Verdict.PASSED, asset_id=case["press"])
    page._data_changed()
    tree = page.structure
    tree.setCurrentItem(tree.items[case["press"]])
    assert page.values.table.rowCount() == 2
    tree.setCurrentItem(rows_below(tree, case["press"])[0])
    assert page.values.table.rowCount() == 1
    assert tree.selected_ids() == []


def test_the_plan_is_dragged_onto_another_element(page, app, case, qtbot):
    tree = page.structure
    tree.setCurrentItem(rows_below(tree, case["press"])[0])
    tree.dropEvent(Dropped(tree, tree.items[case["cabinet"]]))
    qtbot.wait(50)
    assert listed(app, case["campaign"]) == [(case["cabinet"], 1)]
    assert rows_below(tree, case["press"]) == []
    assert len(rows_below(tree, case["cabinet"])) == 1


def test_the_menu_of_the_plan_removes_it(page, app, case, monkeypatch):
    tree = page.structure
    asked = []
    monkeypatch.setattr("okeydocu.ui.campaign_plans.ask_remove",
                        lambda parent, block, booked: asked.append(booked) or True)
    tree.setCurrentItem(rows_below(tree, case["press"])[0])
    menu = page.structure_panel.actions.list_menu()
    assert len(menu.actions()) == 1
    menu.actions()[0].trigger()
    assert asked == [1]
    assert app.service.plan_blocks(case["campaign"]) == []
    assert rows_below(tree, case["press"]) == []


def test_a_tree_that_only_picks_a_place_shows_no_plans(app, case, qtbot):
    tree = StructureTree(app)
    qtbot.addWidget(tree)
    tree.show_root(case["press"], case["campaign"], True)
    assert rows_below(tree, case["press"]) == []
