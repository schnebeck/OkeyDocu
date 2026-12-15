# OkeyDocu - tests/test_guided_instrument.py
# The guide of a step and the instrument's clock in the guided flow, with the simulator.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from datetime import datetime, timedelta

from PySide6.QtGui import QColor, QImage
from PySide6.QtWidgets import QInputDialog

from okeydocu.campaign.service import ClockState
from okeydocu.ui.status_badges import clock_icon

from . import guided_helpers

# pytest looks fixtures up by name in the test module.
page, window = guided_helpers.page, guided_helpers.window


def test_setup_cannot_be_confirmed_before_the_settings_are_ticked(page):
    assert not page.confirm_button.isEnabled()
    page.device_set.setChecked(True)
    assert page.confirm_button.isEnabled()


def test_a_step_with_a_guide_offers_it_and_leaves_the_how_to_it(page):
    assert page.guide_button.isVisibleTo(page) and page.instructions_text.text() == ""
    page.steps.setCurrentRow(1)  # the simulator has no guide for the insulation
    assert not page.guide_button.isVisibleTo(page) and page.instructions_text.text()


def test_the_guide_opens_the_setup_and_the_measuring_window(page, window):
    page.guide_button.click()
    campaign = window.campaign
    assert page._step()["status"] == "active"
    assert campaign.guide_window is not None and campaign.guide_window is campaign.step_window
    assert campaign.guide_window.guide.function == "rlo"
    assert not campaign.guide_window.repeat  # the campaign has no reading of it yet
    campaign.close_guide()


def test_closing_the_guide_with_a_reading_finishes_the_step(page, window):
    page.guide_button.click()
    page.simulate_button.click()
    window.campaign.close_guide()
    steps = window.app.service.steps(page.campaign_id)
    assert steps[0]["status"] == "done"
    assert page.steps.currentRow() == 1


def test_closing_the_guide_without_a_reading_leaves_the_step_open(page, window):
    page.guide_button.click()
    window.campaign.close_guide()
    assert window.app.service.steps(page.campaign_id)[0]["status"] == "active"
    assert page.steps.currentRow() == 0


def _skew_clock(page, seconds):
    campaign = page._campaign()
    meter = page.app.devices.driver(campaign)
    meter._skew = timedelta(seconds=seconds)
    return meter


def test_clock_check_offers_to_set_a_clock_that_is_off(page, monkeypatch):
    meter = _skew_clock(page, 3600)
    questions = _answer_yes(monkeypatch)
    page.window().campaign.check_clock()
    assert round(questions[0]) in (3599, 3600)
    assert abs(meter.read_clock() - datetime.now()) < timedelta(seconds=2)
    assert abs(page._campaign()["clock_offset_s"]) < 2


def test_clock_check_leaves_the_clock_alone_when_declined(page):
    meter = _skew_clock(page, 3600)
    page.window().campaign.check_clock()
    assert meter.read_clock() - datetime.now() > timedelta(seconds=3590)
    assert page._campaign()["clock_offset_s"] > 3590


def test_offset_can_be_stated_by_hand(page, monkeypatch):
    monkeypatch.setattr(QInputDialog, "getInt", lambda *_: (-600, True))
    page.window().campaign.correct_clock()
    assert page._campaign()["clock_offset_s"] == -600


def test_a_clock_in_step_says_nothing(page):
    assert page.window().campaign.clock.state is ClockState.SYNCED
    assert not page.window().campaign.clock.isVisible()
    assert "synchron" in page.window().campaign.clock.toolTip()


def test_badge_changes_when_a_check_finds_a_deviation(page):
    _skew_clock(page, 120)
    page.window().campaign.check_clock()
    assert page.window().campaign.clock.state is ClockState.OFFSET
    assert page.window().campaign.clock.isVisible()


def test_badge_returns_after_the_clock_was_set(page, monkeypatch):
    _skew_clock(page, 120)
    _answer_yes(monkeypatch)
    page.window().campaign.check_clock()
    assert page.window().campaign.clock.state is ClockState.SYNCED


def test_three_states_look_different_without_colour():
    face = QColor("black")
    images = [clock_icon(state, face).toImage().convertToFormat(QImage.Format.Format_Grayscale8)
              for state in ClockState]
    assert images[0] != images[1] != images[2] != images[0]


def _answer_yes(monkeypatch):
    """Choose "Automatisch stellen"; keeps each offset that was asked about."""
    questions = []

    def automatic(_parent, offset):
        questions.append(offset)
        return True

    monkeypatch.setattr("okeydocu.ui.instrument_control.ask_clock_sync", automatic)
    return questions


def test_an_unbroken_link_sets_the_clock_without_fetching_first(page, monkeypatch):
    meter = _skew_clock(page, 120)
    monkeypatch.setattr(meter, "read_measurements", lambda: 1 / 0)  # needs Setup, must not run
    _answer_yes(monkeypatch)
    page.window().campaign.check_clock()
    assert abs(meter.read_clock() - datetime.now()) < timedelta(seconds=2)


def test_after_a_pause_stored_readings_are_fetched_first(page, monkeypatch):
    meter = _skew_clock(page, 120)
    campaign = page.window().campaign
    campaign.pause()
    campaign.resume()
    fetched = []
    original = meter.read_measurements
    monkeypatch.setattr(meter, "read_measurements", lambda: fetched.append(1) or original())
    _answer_yes(monkeypatch)
    campaign.check_clock()
    assert fetched == [1]


def test_a_lost_link_counts_as_a_break_but_a_stop_asked_for_does_not(page):
    from okeydocu.devices import LinkState
    session = page.window().campaign.session
    assert not session.gap
    session._stop.set()
    session._on_state(LinkState.LOST, "")
    assert not session.gap  # leaving on purpose
    session._stop.clear()
    session._on_state(LinkState.LOST, "")
    assert session.gap


def test_a_second_guide_of_the_same_function_runs_shortened(page, window):
    page.guide_button.click()
    page.simulate_button.click()
    window.campaign.close_guide()
    window.campaign.open_guide("rlo")
    assert window.campaign.guide_window.repeat
    window.campaign.close_guide()
