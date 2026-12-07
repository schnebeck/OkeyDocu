# OkeyDocu - tests/test_edge_fields.py
# The fields at the left edge of the campaign page: the list of campaigns and the setup.
# l10n: de
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""What is looked at now and then waits behind a tab at the left edge. The mouse on a tab
shows its field for a look, a click or a key holds it until it is sent away."""

import pytest
from PySide6.QtCore import QPoint, Qt
from PySide6.QtTest import QTest

from okeydocu.l10n import speaking
from okeydocu.ui.board import EDGE
from okeydocu.ui.edge_drawer import LEAVE_POLLS

from .workspace_helpers import record, start, with_asset


@pytest.fixture
def page(window, app, monkeypatch, qtbot):
    with_asset(window, app)
    with speaking("de"):
        start(window, monkeypatch)
        record(window, app)
    window.resize(1500, 800)
    qtbot.wait(50)
    return window.campaign


def on_tab(page, key) -> QPoint:
    return page.rail.tabs[key].mapTo(page, page.rail.tabs[key].rect().center())


def test_without_a_campaign_on_screen_only_the_list_has_a_tab(window):
    page = window.campaign
    assert page.rail.keys() == ["list"]
    assert not window.setup_action.isEnabled()
    page.drawer.toggle("setup")
    assert not page.drawer.shown()


def test_a_campaign_on_screen_brings_the_tab_of_its_setup(page, window):
    assert page.rail.keys() == ["list", "setup"]
    assert [page.rail.tabs[key].text for key in page.rail.keys()] == ["Kampagnen", "Einrichtung"]
    assert window.setup_action.isEnabled()
    page.show_home()
    assert page.rail.keys() == ["list"]


def test_the_page_keeps_the_room_of_the_tabs_free(page, window):
    assert page.layout().contentsMargins().left() == page.rail.room() > EDGE
    window.list_action.setChecked(True)
    page.show_home()
    assert page.rail.keys() == []
    assert page.layout().contentsMargins().left() == EDGE


def test_the_mouse_on_a_tab_shows_its_field_for_a_look(page):
    drawer = page.drawer
    drawer.react(on_tab(page, "setup"))
    assert drawer.shown("setup") and not drawer.held
    assert page.setup.isVisibleTo(page) and not page.list.isVisibleTo(page)
    drawer.react(on_tab(page, "list"))
    assert drawer.shown("list")
    assert page.list.isVisibleTo(page) and not page.setup.isVisibleTo(page)
    for _ in range(LEAVE_POLLS):
        drawer.react(QPoint(900, 200))
    assert not drawer.shown()


def test_a_click_on_a_tab_holds_its_field_until_it_is_sent_away(page):
    drawer = page.drawer
    QTest.mouseClick(page.rail.tabs["setup"], Qt.MouseButton.LeftButton)
    assert drawer.shown("setup") and drawer.held
    for _ in range(2 * LEAVE_POLLS):
        drawer.react(QPoint(900, 200))
    assert drawer.shown("setup")
    QTest.mouseClick(page.rail.tabs["setup"], Qt.MouseButton.LeftButton)
    assert not drawer.shown()


def test_escape_sends_a_held_field_away(page):
    page.drawer.toggle("list")
    assert page.drawer.shown("list")
    QTest.keyClick(page.drawer, Qt.Key.Key_Escape)
    assert not page.drawer.shown()


def test_a_field_goes_with_its_tab(page):
    page.drawer.toggle("setup")
    assert page.drawer.shown("setup")
    page.show_home()
    assert not page.drawer.shown()


def test_the_setup_names_what_the_campaign_is_set_up_with(page):
    assert page.setup.title.text() == "Prüfung Halle"
    names = [row.setting.name for row in page.setup.rows()]
    assert names[:2] == ["Kunde und Anlage", "Prüfer"]
    assert {"Prüfbereiche", "Messgeräte"} <= set(names)
    assert page.setup.row("Kunde und Anlage").setting.lines == ("Muster AG", "Halle 1")
    assert page.setup.row("Prüfer").setting.lines == ("A. Prüfer",)


def test_a_setting_is_changed_from_its_row_and_the_field_gives_way(page, monkeypatch):
    asked = []
    monkeypatch.setattr(type(page), "change_tester", lambda self: asked.append("tester"))
    page.drawer.toggle("setup")
    page.setup.row("tester").button.click()
    assert asked == ["tester"]
    assert not page.drawer.shown()


def test_an_ended_campaign_shows_its_setup_but_changes_nothing(page, app):
    app.service.close(page.campaign_id)
    page.refresh()
    assert "setup" in page.rail.keys()
    assert not any(row.button.isVisibleTo(page.setup) for row in page.setup.rows())
