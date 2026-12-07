# OkeyDocu - tests/test_pce.py
# Sound level meter PCE-428 and calibrator PCE-SC 43: registered, booked, checked against each other.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import statistics
from datetime import date, datetime

import pytest

from okeydocu.campaign.acoustics import Room, k2, k3
from okeydocu.campaign.areas import NOISE_EMISSION, area_of
from okeydocu.campaign.seal import content
from okeydocu.campaign.noise_checks import operating_states
from okeydocu.campaign.records import MANUAL
from okeydocu.devices import LiveReading, driver_info
from okeydocu.devices.guide import READ
from okeydocu.devices.pce import info
from okeydocu.l10n import tr, value_text
from okeydocu.campaign.workplace_eval import workplace_results
from okeydocu.model import DeviceIdentity, MeterMeasurement, Parameter, Quantity, ResultValue, \
    Verdict
from okeydocu.reporting.context_texts import device_fields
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
    site = app.db.save_site("Bay 2", 6.0, 6.0, 2.5, ("top", "front"))
    app.db.add_site_check(site, "alpha", Room(6.0, 6.0, 2.5, ("top", "front")).absorption(0.15))
    app.service.choose_site(created, site)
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
    place = workplace(app, machine)
    reading(app, created, place, "spl_workplace", "58.8", 5)
    reading(app, created, place, "spl_background", "49.3", 6)
    assert app.service.blockers(created) == [
        tr("Noise emission: calibration check after the series missing")]
    check(app, created, "94.4dB", 30)
    assert app.service.blockers(created) == []
    check(app, created, "93.8dB", 50)
    assert app.service.blockers(created) == [
        tr("Noise emission: calibration drifted by {drift} dB, the series is void",
           drift=value_text("0.6"))]


def workplace(app, machine, near: str = "1.2", far: str = "2.4") -> int:
    owner = app.db.asset(machine)["customer_id"]
    place = app.db.add_asset(owner, "workplace", "Front", parent_id=machine)
    if near:
        app.db.set_asset_features(place, {"posture": "standing", "source_near": near,
                                          "source_far": far})
    return place


def reading(app, campaign: int, place: int, function: str, level: str, minute: int,
            state: str = "Pump 50 Hz", peak: str = "") -> None:
    values = [ResultValue("l_aeq", "L_Aeq", Quantity.parse(level + "dB"),
                          Verdict.NOT_EVALUATED, "", "")]
    if peak:
        values.append(ResultValue("l_cpeak", "L_Cpeak", Quantity.parse(peak + "dB"),
                                  Verdict.NOT_EVALUATED, "", ""))
    found = MeterMeasurement(f"uid-{function}-{minute}", function,
                             datetime(2026, 3, 2, 10, minute), Verdict.NOT_EVALUATED,
                             results=tuple(values),
                             parameters=(Parameter("operating_state", state),)
                             if function == "spl_workplace" else ())
    app.service.receive(campaign, LiveReading(found, datetime(2026, 3, 2, 10, minute)),
                        asset_id=place)


def test_the_workplace_result_follows_en_iso_11202_with_the_figures_of_the_sheet(app, machine):
    created = opened(app, machine)
    place = workplace(app, machine)
    for minute, level in enumerate(("49.3", "50.6", "49.3")):
        reading(app, created, place, "spl_background", level, minute)
    for minute, (level, peak) in enumerate((("58.8", "77.6"), ("59.1", "78.1"),
                                            ("56.6", "91.4")), 10):
        reading(app, created, place, "spl_workplace", level, minute, peak=peak)
    found, = workplace_results(app.service, created)
    assert round(found.background_level, 1) == 49.8 and round(found.level, 1) == 58.3
    assert round(found.difference, 1) == 8.5 and round(found.k1, 2) == 0.66
    assert round(found.k3, 1) == 3.6 and found.peak == pytest.approx(91.4)
    assert round(found.result, 1) == 54.0
    assert found.grade == 3  # a meter of class 2
    assert found.uncertainty == pytest.approx(1.6 * (9 + statistics.stdev(
        [58.8, 59.1, 56.6]) ** 2) ** 0.5)


def test_a_workplace_without_background_or_distances_holds_back_the_closing(app, machine):
    created = opened(app, machine)
    place = workplace(app, machine, near="")
    reading(app, created, place, "spl_workplace", "58.8", 5)
    blockers = app.service.blockers(created)
    assert tr("Noise emission: background noise missing at {place}", place="Front") in blockers
    assert tr("Noise emission: distances to the main source missing at {place}",
              place="Front") in blockers


def test_a_bay_open_above_and_in_front_gives_the_absorption_and_corrections_of_the_sheet():
    room = Room(6.0, 6.0, 2.5, ("top", "front"))
    area = room.absorption(0.15)
    assert area == pytest.approx(63.15) and room.proportioned()  # the sheet: 63.2
    assert round(k2(94.9, area), 2) == 8.46  # the box 1 m round a machine of 3.8 x 2.4 x 2.4
    assert round(k3(1.2, 2.4, area), 1) == 3.6
    assert k3(0.1, 0.2, 0.5) == 7.0  # never above 7 dB
    assert not Room(9.0, 4.0, 2.5).proportioned()


def test_noise_emission_asks_for_a_qualified_site_and_seals_a_copy_of_it(app, machine):
    created = opened(app, machine)
    site = app.service.campaign_site(created)
    assert site["name"] == "Bay 2"
    assert site["check"]["absorption_m2"] == pytest.approx(63.15)
    check(app, created, "94.0dB", 0)
    app.service.drop_site(created)
    assert tr("Noise emission: measuring site missing") in app.service.blockers(created)
    bare = app.db.save_site("Hall", 20.0, 12.0, 8.0)
    app.service.choose_site(created, bare)
    assert tr("Noise emission: measuring site not qualified") in app.service.blockers(created)
    assert b"Hall" in content(app.db, created, "2026-03-02T10:00:00")
    app.db.save_site("Hall renamed", 20.0, 12.0, 8.0, site_id=bare)
    assert app.service.campaign_site(created)["name"] == "Hall"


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


def test_a_reading_at_the_workplace_carries_its_operating_state_and_offers_it_again(
        window, app, machine):
    created = opened(app, machine)
    owner = app.db.asset(machine)["customer_id"]
    place = app.db.add_asset(owner, "workplace", "Front", parent_id=machine)
    guide = MeasuringWindow(app, created, info.METER_KEY, "spl_workplace", place)
    guide.go_to(READ)
    form = guide.read_form
    for row, text in zip(form.rows, ("58.8", "77.6", "", "30")):
        row[0].setText(text)
    assert form.measurement("spl_workplace") is None  # the state is asked first
    form.state.setEditText("Full load")
    taken = form.measurement("spl_workplace")
    assert [(p.key, p.value) for p in taken.parameters] == [("operating_state", "Full load")]
    app.service.receive(created, LiveReading(taken, datetime(2026, 3, 2, 9, 5)))
    guide.go_to(READ)
    assert operating_states(app.service, created) == ["Full load"]
    assert form.state.itemText(0) == "Full load"
    guide.close()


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
