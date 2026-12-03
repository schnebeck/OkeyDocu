# OkeyDocu - tests/test_pce.py
# Sound level meter PCE-428 and calibrator PCE-SC 43: registered, booked, checked against each other.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from datetime import date, datetime

import pytest

from okeydocu.campaign.areas import NOISE_EMISSION, area_of
from okeydocu.campaign.records import MANUAL
from okeydocu.devices import driver_info
from okeydocu.devices.guide import READ
from okeydocu.devices.pce import info
from okeydocu.l10n import tr, value_text
from okeydocu.model import DeviceIdentity, Quantity, ResultValue, Verdict
from okeydocu.reporting.context import device_fields
from okeydocu.ui.front_panel import FrontPanel
from okeydocu.ui.instrument_booking import SLOT, InstrumentBookingOverlay
from okeydocu.ui.instrument_pictures import instrument_picture
from okeydocu.ui.measuring_window import MeasuringWindow

METER_SERIAL, CALIBRATOR_SERIAL = "EX-0428", "EX-0043"  # invented


@pytest.fixture
def machine(app):
    info.METER.save(DeviceIdentity("", "", METER_SERIAL, calibrated_on=date(2026, 1, 15),
                                   name="Sound 1"))
    info.CALIBRATOR.save(DeviceIdentity("", "", CALIBRATOR_SERIAL, name="Cal 1"))
    owner = app.db.add_customer("Example Works")
    return app.db.add_asset(owner, "machine", "Press")


def opened(app, machine) -> int:
    created = app.service.create(machine, "Noise", "Inspector", driver_key=info.METER_KEY,
                                 identity=info.METER.identity_of(METER_SERIAL))
    app.service.book(created, info.CALIBRATOR_KEY,
                     info.CALIBRATOR.identity_of(CALIBRATOR_SERIAL), beside=True)
    app.service.book_area(created, NOISE_EMISSION)
    return created


def check(app, campaign: int, level: str, minute: int) -> None:
    value = ResultValue("l_cal", "L", Quantity.parse(level), Verdict.NOT_EVALUATED, "", "")
    app.service.add_measurement(campaign, "spl_check", [value],
                                datetime(2026, 3, 2, 9, minute), Verdict.NOT_EVALUATED)


def test_both_are_registered_with_their_class_and_the_report_names_it(machine):
    meter = info.METER.identity_of(METER_SERIAL)
    assert (meter.manufacturer, meter.model) == (info.MAKER, "PCE-428")
    fields = device_fields(meter, date(2026, 3, 2), info.METER_KEY)
    assert fields["accuracy"] == tr("Class 2 to IEC 61672-1")
    assert driver_info(info.CALIBRATOR_KEY).calibrator


def test_a_calibrator_stands_beside_and_never_carries_a_campaign(app, window, machine):
    created = app.service.create(machine, "By hand", "Inspector")
    card = InstrumentBookingOverlay(app, created, window)
    for row in range(card.offered.count()):
        item = card.offered.item(row)
        item.setSelected(item.data(SLOT).key == info.CALIBRATOR_KEY)
    card.book()
    assert app.service.campaign(created)["driver"] == MANUAL
    assert [booked.driver for booked in app.service.instruments(created)] == \
        [info.CALIBRATOR_KEY]


def test_a_calibration_check_belongs_to_noise_emission():
    assert area_of("spl_check") == NOISE_EMISSION and area_of("riso") != NOISE_EMISSION


def test_a_series_needs_a_check_before_and_after_that_agree_within_half_a_decibel(
        app, machine):
    created = opened(app, machine)
    assert app.service.blockers(created) == [
        tr("{area}: nothing measured yet", area=tr("Noise emission"))]
    check(app, created, "94.0dB", 0)
    assert app.service.blockers(created) == [
        tr("Noise emission: calibration check after the series missing")]
    check(app, created, "94.4dB", 30)
    assert app.service.blockers(created) == []
    check(app, created, "93.8dB", 50)
    assert app.service.blockers(created) == [
        tr("Noise emission: calibration drifted by {drift} dB, the series is void",
           drift=value_text("0.6"))]


def test_a_calibrator_of_class_2_is_named_as_a_departure_without_blocking(app, machine):
    created = opened(app, machine)
    assert app.service.area_departures(created) == [
        tr("Calibrator of class {found}: the norms ask for class 1", found=2)]


def test_the_guide_reads_the_level_and_files_it_as_the_meters(window, app, machine):
    created = opened(app, machine)
    page = window.campaign
    page.show_campaign(created)
    starter = page.free.starter
    starter.choice.setCurrentIndex(starter.choice.findData("spl_check"))
    starter.button.click()
    guide = page.guide_window
    guide._choose(guide.root)
    guide.go_to(READ)
    guide.read_form.rows[0][0].setText("94.1")
    guide.take_read.click()
    row, = app.service.measurements(created)
    assert (row["function"], row["device_serial"]) == ("spl_check", METER_SERIAL)


def test_the_stations_put_windscreen_and_calibrator_on_the_microphone(window, app, machine):
    guide = MeasuringWindow(app, opened(app, machine), info.METER_KEY, "spl_check", machine)
    seen = []
    for _ in range(len(guide.flow) - 1):
        guide.next.click()
        seen.append((guide.bench.panel.attached, guide.bench.panel.pointed))
    assert seen[0] == (("windscreen",), ("windscreen",))
    assert seen[1] == (("calibrator",), ("calibrator",))
    assert seen[-1][0] == ("calibrator",)
    guide.close()


def test_a_drawing_without_a_knob_is_shown_and_takes_no_click(qapp):
    panel = FrontPanel(info.METER_DRIVER.panel)
    panel.resize(300, 600)
    panel.grab()
    assert panel.knob is None
    assert not instrument_picture(info.METER_KEY, 40, 80).isNull()
    assert not instrument_picture(info.CALIBRATOR_KEY, 80, 40).isNull()
