# OkeyDocu - tests/test_bm877.py
# A meter read by eye: its dial, its registration, its readings typed in, and campaigns it
# carries or stands beside.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from datetime import date

import pytest
from PySide6.QtCore import QRectF
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import QLabel

from okeydocu.campaign.records import MANUAL
from okeydocu.devices import find_instruments, is_manual
from okeydocu.devices.brymen import guides, info, panel
from okeydocu.devices.brymen.screens import insulation
from okeydocu.devices.guide import CONNECT, READ, REMOTE
from okeydocu.model import DeviceIdentity, Verdict, conductor_of
from okeydocu.ui.instrument_booking import InstrumentBookingOverlay
from okeydocu.ui.lcd_art import paint_lcd
from okeydocu.ui.measuring_window import MeasuringWindow

SERIAL = "EX-0042"  # invented
OHM = chr(0x3A9)


@pytest.fixture
def meter():
    return info.save(DeviceIdentity("", "", SERIAL, calibrated_on=date(2026, 1, 15),
                                    recalibration_due=date(2027, 1, 15), name="Bench"))


@pytest.fixture
def machine(app):
    owner = app.db.add_customer("Example Works")
    return app.db.add_asset(owner, "machine", "Press")


def opened(app, machine):
    return app.service.create(machine, "Inspection", "Inspector", driver_key=info.KEY,
                              identity=info.identity_of(SERIAL))


def test_the_dial_has_ten_detents_from_off_round_to_one_kilovolt():
    assert panel.angle_of(panel.OFF) == -117 and panel.angle_of(panel.INS_1000) == 45
    for value in panel.VALUES:
        assert panel.value_at(panel.angle_of(value)) == value
    assert panel.value_at(120) == panel.INS_1000 and panel.value_at(-170) == panel.OFF


def test_a_registered_meter_is_offered_and_tells_who_it_is(meter):
    assert is_manual(info.KEY) and meter.port == SERIAL
    assert any(found.port == SERIAL for found in find_instruments())
    who = info.identity_of(SERIAL)
    assert (who.manufacturer, who.model, who.name) == (info.MAKER, info.MODEL, "Bench")
    assert who.recalibration_due == date(2027, 1, 15)
    info.DRIVER.registration.forget(SERIAL)
    assert not any(found.port == SERIAL for found in find_instruments())


def test_a_campaign_it_carries_reads_it_by_eye_and_files_the_figures_as_its_own(
        window, app, meter, machine):
    created = opened(app, machine)
    page = window.campaign
    page.show_campaign(created)
    assert not app.service.awaits_instrument(created)
    assert page._driver(app.service.campaign(created)) is None
    starter = page.free.starter
    starter.choice.setCurrentIndex(starter.choice.findData("riso"))
    starter.button.click()
    guide = page.guide_window
    guide._choose(guide.root)
    guide.go_to(READ)
    resistance, volts = guide.read_form.rows
    resistance[0].setText(">550")
    volts[0].setText("523")
    guide.take_read.click()
    row = app.service.measurements(created)[0]
    assert (row["source"], row["device_serial"], row["verdict"]) == \
        (f"device:{info.KEY}", SERIAL, Verdict.PASSED.value)
    assert guide.reading is not None  # the drawn display shows what was typed in


def test_what_the_meter_cannot_show_is_refused(window, app, meter, machine):
    guide = MeasuringWindow(app, opened(app, machine), info.KEY, "rlo", machine)
    guide.go_to(READ)
    value, _unit, limit = guide.read_form.rows[0]
    value.setText("30")  # the meter shows 21.99 ohms at most
    assert guide.read_form.measurement("rlo") is None
    value.setText("0,12")
    limit.setText(f"0.1{OHM}")
    taken = guide.read_form.measurement("rlo")
    assert taken.verdict == Verdict.FAILED and taken.results[0].upper_limit == f"<0.1{OHM}"
    guide.close()


def test_a_click_on_the_drawn_dial_says_where_the_switch_stands(window, app, meter, machine):
    guide = MeasuringWindow(app, opened(app, machine), info.KEY, "riso", machine)
    guide._turned_by_hand(panel.INS_250)
    assert guide.position.value == panel.INS_250 and "riso" in guide.position.functions
    assert guide.guide.served_at(panel.INS_250)
    guide.close()


def test_a_campaign_by_hand_takes_it_as_its_own_and_lets_it_go_again(window, app, meter,
                                                                   machine):
    created = app.service.create(machine, "Inspection", "Inspector")
    card = InstrumentBookingOverlay(app, created, window, chooser=window.campaign.free.starter
                                    .chooser)
    card.search.setText("bm877")
    shown = [card.offered.item(row) for row in range(card.offered.count())
             if not card.offered.item(row).isHidden()]
    assert [item.text() for item in shown] == [meter.label]
    shown[0].setSelected(True)
    card.book()
    assert app.service.campaign(created)["driver"] == info.KEY
    card.booked.setCurrentRow(0)
    assert card.release_button.isEnabled()  # nothing hangs on a meter read by eye
    assert card.choose_button.isEnabled()
    card.choose()
    assert card.booked.item(0).font().bold()  # the instrument measured with
    card.release()
    assert app.service.campaign(created)["driver"] == MANUAL


def test_earth_and_insulation_are_started_at_the_test_point_with_the_remote_probe(
        window, app, meter, machine):
    for function, jack in (("rlo", "jack-earth"), ("riso", "jack-v")):
        remote = [lead for lead in guides.GUIDES[function].leads if lead.tool == REMOTE]
        assert [lead.row for lead in remote] == [jack]
        guide = MeasuringWindow(app, opened(app, machine), info.KEY, function, machine)
        assert guide.bench.panel.front.elementExists(jack.replace("jack-", "contacts-"))
        guide.go_to(CONNECT)
        guide.bench.finish()
        assert not guide.bench.grab().isNull()
        guide.close()


def test_beside_another_instrument_it_is_chosen_by_search_with_the_measurement_wanted(
        window, app, meter, machine):
    created = opened(app, machine)
    beside = app.service.book(created, "climate-simulator", None, beside=True)
    window.campaign.show_campaign(created)
    starter = window.campaign.free.starter
    assert starter.chooser.isVisibleTo(window) and starter.chooser.slot == 0
    assert [entry.slot for entry in starter.chooser.offered if entry.matches("umgebung")] == \
        [beside]
    assert starter.slot_of("ambient") == beside  # no other instrument guides through it
    search = starter.chooser.search
    search.show_offered(starter.chooser.offered, starter.chooser.slot)
    search.typed.setText("Umgebung")
    search._take_first()
    assert starter.chooser.slot == beside and starter.choice.currentData() == "ambient"
    search.show_offered(starter.chooser.offered, starter.chooser.slot)
    search.typed.setText("isolation")
    search._take_first()
    assert starter.chooser.slot == 0 and starter.choice.currentData() == "riso"


def test_the_instruments_menu_books_and_chooses_the_instrument_to_measure_with(
        window, app, meter, machine):
    created = opened(app, machine)
    window.campaign.show_campaign(created)
    starter = window.campaign.free.starter
    assert starter.chooser.isVisibleTo(window)  # one instrument, shown all the same
    beside = app.service.book(created, "climate-simulator", None, beside=True)
    window.campaign.show_campaign(created)
    menu = window.instrument_menu
    menu._refresh()
    listed = [action for action in menu.choose_menu.actions() if action.isCheckable()]
    assert [action.isChecked() for action in listed] == [True, False]
    assert menu.book_action.isEnabled() and info.MODEL in menu.name.text()
    assert menu.detail.text() == SERIAL and menu.info_action.isEnabled()
    assert not any(proxy.isEnabled() for proxy in menu.own)  # read by eye: nothing to fetch
    listed[1].trigger()
    assert starter.chooser.slot == beside and starter.choice.currentData() == "ambient"
    menu._refresh()
    assert "Klimasensor" in menu.name.text()


def test_the_menu_chooses_the_instrument_while_measuring_is_paused_and_the_choice_holds(
        window, app, meter, machine):
    created = opened(app, machine)
    beside = app.service.book(created, "climate-simulator", None, beside=True)
    page = window.campaign
    page.show_campaign(created)
    page.free.show_idle("paused")
    menu = window.instrument_menu
    menu._refresh()
    listed = [action for action in menu.choose_menu.actions() if action.isCheckable()]
    assert all(action.isEnabled() for action in listed)
    listed[1].trigger()
    menu._refresh()
    assert "Klimasensor" in menu.name.text()
    page.show_campaign(created)  # measuring goes on with the instrument chosen
    assert page.free.starter.chooser.slot == beside
    assert page.free.starter.choice.currentData() == "ambient"


def test_the_info_card_shows_the_calibration_dates(window, app, meter, machine):
    from okeydocu.ui.instrument_info import InstrumentInfoOverlay
    card = InstrumentInfoOverlay(app.service.instruments(opened(app, machine))[0], window)
    shown = [label.text() for label in card.findChildren(QLabel)]
    assert SERIAL in shown and "15.01.2027" in shown
    card.reject()


def test_the_info_card_opens_over_the_main_window_not_the_closing_menu(
        window, app, meter, machine, monkeypatch):
    from okeydocu.ui.instrument_info import InstrumentInfoOverlay
    window.campaign.show_campaign(opened(app, machine))
    parents = []
    monkeypatch.setattr(InstrumentInfoOverlay, "exec",
                        lambda card: parents.append(card.parentWidget()) or 0)
    menu = window.instrument_menu
    menu._refresh()
    menu.info_action.trigger()
    assert parents == [window]


def test_insulation_is_read_off_pair_by_pair_as_far_as_the_test_point_has_conductors(
        window, app, meter, machine):
    app.db.set_asset_features(machine, {"line_conductors": "1", "n_conductor": "with N"})
    guide = MeasuringWindow(app, opened(app, machine), info.KEY, "riso", machine)
    taken = []
    guide.sensor_read.connect(taken.append)
    guide._choose(machine)
    guide.go_to(READ)
    form = guide.read_form
    assert [form.path.itemData(row) for row in range(form.path.count())] == ["L1-PE", "N-PE"]
    for _ in range(2):
        form.rows[0][0].setText(">550")
        form.rows[1][0].setText("523")
        guide.take_read.click()
    assert [conductor_of(reading.measurement.parameters) for reading in taken] == \
        ["L1-PE", "N-PE"]
    assert form.path.itemText(0).endswith("L1-PE") and form.path.itemText(0) != "L1-PE"
    assert "Leiterpaare gemessen" in guide.read_done.text()
    assert "Weiter messen" in guide.read_done.text()  # where to measure next, once all are
    guide.close()


def test_winding_limits_follow_iec_60034_27_4_by_machine_and_rated_voltage():
    from okeydocu.campaign.winding_limits import winding_limits
    rated = lambda volts: (lambda key: volts if key == "rated_voltage" else "")  # noqa: E731
    assert winding_limits("electric_engine", rated("400 V")) == {"riso": f"5M{OHM}"}
    assert winding_limits("generator", rated("6000 V")) == {"riso": f"100M{OHM}", "pi": "2"}
    assert winding_limits("electric_engine", rated("")) == {"riso": f"5M{OHM}"}
    assert winding_limits("machine", rated("400 V")) == {}


def test_the_polarization_index_gets_a_limit_only_at_a_high_voltage_winding(window, app, meter):
    owner = app.db.add_customer("Example Works")
    low = app.db.add_asset(owner, "electric_engine", "Pump motor")
    app.db.set_asset_features(low, {"rated_voltage": "400"})
    high = app.db.add_asset(owner, "electric_engine", "Mill motor")
    app.db.set_asset_features(high, {"rated_voltage": "6000"})
    for element, proposed in ((low, ""), (high, "2")):
        guide = MeasuringWindow(app, opened(app, element), info.KEY, "pi", element)
        guide._choose(element)
        guide.go_to(READ)
        limit = guide.read_form.rows[0][2]
        assert limit.text() == proposed
        guide.close()


def test_the_display_draws_a_reading_typed_in(qapp):
    image = QImage(400, 300, QImage.Format.Format_ARGB32)
    painter = QPainter(image)
    paint_lcd(painter, QRectF(0, 0, 400, 300), insulation(500),
              {"riso": f"> 550 M{OHM}", "u_iso": "523 V"})
    painter.end()
    assert not image.isNull()
