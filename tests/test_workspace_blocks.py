# OkeyDocu - tests/test_workspace_blocks.py
# The blocks of the campaign workspace: closed frames that share their edges.
# l10n: de
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The head stands free above the work. The row measuring starts from, the board and the row
that ends the campaign stand below each other as the rows of one table. What they hold begins
and ends on the same two lines down the window."""

import pytest
from PySide6.QtCore import QPoint

from okeydocu.l10n import speaking
from okeydocu.ui.board import GUTTER, UNIT, Board, row_height
from okeydocu.ui.framed import Framed

from .workspace_helpers import record, start, with_asset


@pytest.fixture
def page(window, app, monkeypatch, qtbot):
    with_asset(window, app)
    with speaking("de"):
        start(window, monkeypatch, simulated=True)
        record(window, app)
    window.resize(1500, 800)
    qtbot.wait(50)
    return window.campaign


def left(widget, page) -> int:
    return widget.mapTo(page, QPoint(0, 0)).x()


def right(widget, page) -> int:
    return left(widget, page) + widget.width()


def top(widget, page) -> int:
    return widget.mapTo(page, QPoint(0, 0)).y()


def bottom(widget, page) -> int:
    return top(widget, page) + widget.height()


def test_the_head_names_the_campaign_and_whom_it_is_for(page):
    assert not isinstance(page.header, Framed)
    assert page.header.title.text() == "Prüfung Halle"
    assert "Muster AG" in page.header.text() and "Halle 1" in page.header.text()


def test_the_head_is_as_high_whatever_it_says(page, app):
    """One line below the title; a long text is cut, not wrapped."""
    before = page.header.sizeHint().height()
    campaign = page.campaign_id
    app.db.execute("UPDATE campaigns SET contact = ? WHERE id = ?", "Contact " * 60, campaign)
    page.show_campaign(campaign)
    assert page.header.sizeHint().height() == before
    assert page.header.minimumSizeHint().width() < page.width()


def test_the_rows_around_the_board_are_blocks_as_wide_as_the_board(page):
    for block in (page.free, page.closing):
        assert isinstance(block, Framed)
        assert left(block, page) == left(page.board, page)
        assert right(block, page) == right(page.board, page)


def test_measure_row_board_and_closing_row_are_the_rows_of_one_table(page):
    """One frame around all three, a line between them and no room."""
    assert top(page.board, page) == bottom(page.free, page)
    assert top(page.closing, page) == bottom(page.board, page)
    assert page.free.top and page.free.joined
    assert not page.board.top
    assert not page.closing.top


def test_the_measure_row_holds_controls_of_one_height(page):
    shown = [page.free.starter.chooser, page.free.pause_button, page.free.starter.button,
             page.free.manual_button]
    assert all(control.isVisibleTo(page) for control in shown)
    assert {control.height() for control in shown} == {row_height()}


def test_the_board_keeps_its_place_when_measuring_pauses(page, qtbot):
    before = top(page.board, page)
    assert page.current_work() is page.free
    page.free.pause_button.click()
    qtbot.wait(50)
    with speaking("de"):
        page.refresh()
    assert page.free.isVisible() and not page.free.leading
    assert page.free.resume_button.isVisible() and not page.free.pause_button.isVisible()
    assert not page.free.starter.isVisible()
    assert page.instrument_state.said.endswith("unterbrochen")
    assert page.current_work() is None
    assert top(page.board, page) == before


def test_an_ended_campaign_goes_without_the_measure_row(page, app, qtbot):
    """Nothing is measured for it: the board begins the frame itself."""
    app.service.close(page.campaign_id)
    page.refresh()
    qtbot.wait(50)
    assert not page.free.isVisible()
    assert page.board.top
    assert top(page.board, page) == bottom(page.header, page)


def test_the_rows_begin_and_end_on_the_same_lines(page):
    assert left(page.free.starter.chooser, page) == left(page.structure_panel.search, page)
    ends = (page.free.manual_button, page.values.find, page.closing.finish_button)
    assert len({right(widget, page) for widget in ends}) == 1


def test_buttons_stand_twice_as_far_apart_as_from_the_frame(page):
    shown = [button for button in page.closing.buttons if button.isVisibleTo(page)]
    assert len(shown) > 1
    gaps = {left(after, page) - right(before, page) for before, after in zip(shown, shown[1:])}
    assert gaps == {2 * UNIT}
    assert right(page.closing, page) - right(shown[-1], page) == UNIT + 1  # the frame's line


def test_no_line_of_the_board_ends_in_nothing(page):
    """The rule between the panes is a bare line from the bars to the frame."""
    assert isinstance(page.board, Board)
    assert page.board.splitter.handleWidth() == 1
    assert page.values.bar.ruled and page.structure_panel.bar.ruled


def test_no_block_touches_the_window_border(page):
    edges = page.layout().contentsMargins()
    assert min(edges.left(), edges.top(), edges.right(), edges.bottom()) > 0


def test_the_photo_timeline_is_a_block_of_its_own(page):
    """A closed frame, as far from the board as the columns are from each other."""
    assert isinstance(page.timeline, Framed) and page.timeline.top and not page.timeline.joined
    assert page.work.handleWidth() == page.running.handleWidth() == GUTTER


def test_below_the_photo_timeline_the_closing_row_is_a_block_of_its_own(page, qtbot):
    page.timeline.show()
    page._part_closing()
    qtbot.wait(50)
    assert page.closing.top
    assert top(page.closing, page) == bottom(page.timeline, page) + GUTTER
    page.timeline.hide()
    page._part_closing()
    qtbot.wait(50)
    assert not page.closing.top
    assert top(page.closing, page) == bottom(page.board, page)
