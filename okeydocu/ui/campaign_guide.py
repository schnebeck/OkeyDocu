# OkeyDocu - okeydocu/ui/campaign_guide.py
# A guided measurement opened from a campaign: where its readings go, what it is told.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The window stays open beside the campaign, which keeps receiving. The element kept at the
first station becomes where the campaign's readings go, so the result of the last station
lands there. Where new elements hang is kept per campaign until it is changed. A guide of an
instrument booked beside the campaign's own brings that instrument along: the window holds it
open, takes its reading and the reading is filed as that instrument's."""

from __future__ import annotations

from shiboken6 import isValid

from ..campaign.measuring_place import measured_functions
from ..devices import Capability, DeviceError, create_driver, driver_info, is_manual
from .measuring_window import MeasuringWindow


class CampaignGuide:
    """Mixed into the campaign page."""

    guide_window: MeasuringWindow | None = None
    step_window: MeasuringWindow | None = None  # the guide open for a test plan step
    position = None  # where the switch stood when the instrument was asked last
    new_parents: dict[int, int] | None = None  # campaign to where new elements hang

    def guide_step(self, function: str, asset_id: int | None) -> None:
        """The guide of a test plan step, at the step's element where it names one. Closing
        it tells the plan; a guide it replaces stays the plan's no more."""
        self.step_window = None
        self.open_guide(function, asset_id)
        self.step_window = self.guide_window

    def open_guide(self, function: str, asset_id: int | None = None) -> None:
        campaign = self._campaign()
        if campaign is None:
            return
        self.close_guide()
        if self.new_parents is None:
            self.new_parents = {}
        campaign_id = campaign["id"]
        driver = self.session.driver if self.session is not None else None
        simulated = driver is not None and Capability.SIMULATED_TRIGGER in driver.capabilities
        slot = self.free.starter.slot_of(function)
        booked = self.app.service.instrument(campaign_id, slot) if slot else None
        try:  # a sensor is held by the window; a meter read by eye needs nothing held
            sensor = create_driver(booked.driver, port=booked.identity.serial_no) \
                if booked is not None and not is_manual(booked.driver) else None
        except DeviceError:
            return
        key = booked.driver if booked else campaign["driver"]
        window = MeasuringWindow(self.app, campaign_id, key, function,
                                 asset_id or self.place_targets.get(campaign_id),
                                 self.new_parents.get(campaign_id), self.window(),
                                 repeat=not self._first(campaign_id, key, function),
                                 simulated=simulated and booked is None, sensor=sensor)
        window.sensor_read.connect(lambda reading: self._guide_took(campaign_id, slot, window, reading))
        window.dial_turned.connect(self._guide_turns_dial)
        window.simulate_wanted.connect(self._guide_simulates)
        window.place_kept.connect(lambda asset_id: self._guide_place(campaign_id, asset_id))
        window.parent_chosen.connect(
            lambda parent_id: self.new_parents.__setitem__(campaign_id, parent_id))
        window.selector_wanted.connect(self._guide_asks_selector)
        types = driver is not None and Capability.TYPE_VALUE in driver.capabilities
        if booked is None and types:  # only the campaign's own instrument has a session
            window.types_values = True
            window.value_typed.connect(self.session.enter_value)
        window.finished.connect(lambda _: self._guide_closed(window))
        self.guide_window = window
        window.show()
        if self.position is not None:
            window.show_selector(self.position)

    def _first(self, campaign_id: int, driver: str, function: str) -> bool:
        """Whether the campaign has no reading yet that ends the guide of `function`."""
        info = driver_info(driver)
        guide = info.guide(function) if info is not None and function in info.guided else None
        measured = measured_functions(self.app.db, campaign_id)
        return guide is not None and not any(guide.ended_by(key) for key in measured)

    def _guide_place(self, campaign_id: int, asset_id: int) -> None:
        self.place_targets[campaign_id] = asset_id
        if campaign_id == self.campaign_id:
            self._refresh_structure()
            self.structure.select(asset_id)
            self.values.show_point(asset_id)

    def _guide_asks_selector(self) -> None:
        if self.session is not None and self.live_id == self.campaign_id:
            self.session.read_selector()

    def _guide_turns_dial(self, value: int) -> None:
        """A click on the drawn dial turns the switch of an instrument that lets itself be
        turned that way, a simulated one; a real one is asked where it stands."""
        driver = self.session.driver if self.session is not None else None
        if hasattr(driver, "turn"):
            driver.turn(value)
        self._guide_asks_selector()

    def _guide_simulates(self, function: str) -> None:
        driver = self.session.driver if self.session is not None else None
        if driver is not None and function in getattr(driver, "simulated_functions", ()):
            driver.simulate_measurement(function)

    def _guide_took(self, campaign_id: int, slot: int, window, reading) -> None:
        """A reading the window took from the instrument it holds."""
        self._received(campaign_id, reading, slot)
        if isValid(window):
            window.show_reading(reading)

    def _guide_closed(self, window: MeasuringWindow) -> None:
        if self.guide_window is window:
            self.guide_window = None
        window.deleteLater()
        if self.step_window is window:
            self.step_window = None
            self.guided.guide_closed()
        self._update()

    def close_guide(self) -> None:
        window, self.guide_window = self.guide_window, None
        if window is not None and isValid(window):
            window.close()

    def guide_selector(self, position) -> None:
        self.position = position
        self.free.starter.follow(position)
        if self.guide_window is not None and isValid(self.guide_window):
            self.guide_window.show_selector(position)

    def guide_entered(self, failure: str) -> None:
        if self.guide_window is not None and isValid(self.guide_window):
            self.guide_window.value_entered(failure)

    def guide_reading(self, campaign_id: int, reading) -> None:
        window = self.guide_window
        if window is not None and isValid(window) and campaign_id == self.live_id:
            window.show_reading(reading)
