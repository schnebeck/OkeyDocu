# OkeyDocu - tests/test_photo_follows_table.py
# A measurement chosen in the table takes the photo timeline to its photo.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import pytest

from okeydocu.ui.common import ROW_ID
from okeydocu.ui.photo_timeline_data import TimelineData

from .photo_ui_helpers import (
    centre_of,
    click,
    make_campaign,
    mark_point,
    open_timeline,
    photo_ids,
)


@pytest.fixture
def case(app, asset, tmp_path):
    """Measurements at minute 0, 10 and 20; photos at minute 1 and 11, so the last
    measurement has none."""
    campaign, marks = make_campaign(app, asset, tmp_path)
    return campaign, marks, photo_ids(app, campaign)


@pytest.fixture
def timeline(qtbot, app, case):
    """Zoomed in, so the tracks have somewhere to go."""
    widget = open_timeline(qtbot, app, case[0])
    view = widget.view
    view.axis.zoom_at(view.axis.left, 6.0)
    view.fitted = False
    view.relayout()
    return widget


def off_middle(view, photo_id) -> float:
    return abs(centre_of(view, photo_id).x() - (view.axis.left + view.axis.width) / 2)


def test_the_photo_of_the_chosen_measurement_is_chosen_and_in_the_middle(timeline, case):
    _, marks, photos = case
    view = timeline.view
    zoom = view.axis.px_per_s
    assert off_middle(view, photos[1]) > 50
    timeline.select_measurement(marks[1])
    assert view.selected == photos[1] and view.chosen_mark == marks[1]
    assert off_middle(view, photos[1]) <= 1
    assert view.axis.px_per_s == zoom
    timeline.select_measurement(marks[0])
    assert view.selected == photos[0]
    assert off_middle(view, photos[0]) <= 1


def test_a_measurement_without_a_photo_leaves_the_tracks_and_the_chosen_photo(timeline, case):
    _, marks, photos = case
    view = timeline.view
    timeline.select_measurement(marks[1])
    before = view.axis.start
    timeline.select_measurement(marks[2])
    assert view.chosen_mark == marks[2]
    assert (view.axis.start, view.selected) == (before, photos[1])


def test_the_measurement_chosen_already_moves_nothing(timeline, case):
    _, marks, photos = case
    view = timeline.view
    timeline.select_measurement(marks[1])
    view.pan_by(120)
    view.set_selected(photos[0])
    before = view.axis.start
    timeline.select_measurement(marks[1])
    assert (view.axis.start, view.selected) == (before, photos[0])


def test_of_several_photos_the_earliest_is_taken(app, case):
    campaign, marks, photos = case
    app.service.pin_photo(photos[0], marks[1])
    data = TimelineData.from_rows(
        app.service.measurements(campaign), app.service.photos(campaign), [], 0.0, str)
    places = data.places()
    assert places[photos[0]] < places[photos[1]]
    assert data.first_photo_of(marks[1]) == photos[0]
    assert data.first_photo_of(marks[0]) is None
    assert data.first_photo_of(None) is None


def shown_in_window(window, app, campaign):
    page = window.campaign
    page.refresh()
    page.show_campaign(campaign)
    return page


def row_of(table, measurement_id) -> int:
    return next(row for row in range(table.rowCount())
                if table.item(row, 0).data(ROW_ID) == measurement_id)


def test_a_row_of_the_table_takes_the_open_timeline_to_its_photo(window, app, case):
    campaign, marks, photos = case
    page = shown_in_window(window, app, campaign)
    page.timeline_action.setChecked(True)
    view = page.timeline.view
    view.axis.zoom_at(view.axis.left, 6.0)
    view.relayout()
    page.values.table.setCurrentCell(row_of(page.values.table, marks[1]), 0)
    assert view.selected == photos[1]
    assert off_middle(view, photos[1]) <= 1


def test_a_hidden_timeline_chooses_the_photo_and_stays_fitted(window, app, case):
    campaign, marks, photos = case
    page = shown_in_window(window, app, campaign)
    view = page.timeline.view
    assert not page.timeline.isVisible()
    page.values.table.setCurrentCell(row_of(page.values.table, marks[1]), 0)
    assert view.selected == photos[1] and view.fitted


def test_a_click_on_a_mark_chooses_the_row_and_the_tracks_stay(window, app, case):
    campaign, marks, _ = case
    page = shown_in_window(window, app, campaign)
    page.timeline_action.setChecked(True)
    view = page.timeline.view
    view.axis.zoom_at(view.axis.left, 2.0)
    view.fitted = False
    view.relayout()
    before = view.axis.start
    click(view, mark_point(view, marks[1]))
    assert page.values.table.currentRow() == row_of(page.values.table, marks[1])
    assert view.axis.start == before
