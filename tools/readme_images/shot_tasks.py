# OkeyDocu - tools/readme_images/shot_tasks.py
# Pictures of the measuring tasks of a role and of the instruments booked into a campaign.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Writes tasks (the card of the measuring tasks, three of the manufacturer's ticked), noise
(the campaign of the noise test project: its task as numbered steps, the role in the status
bar) and instruments-booked (the card that books instruments in and out, a climate sensor and
a meter read by eye beside the PROFITEST PRIME, a sound level meter and its calibrator to
add). Instruments and sensors are invented."""
import pytest

from okeydocu import testprojects
from okeydocu.devices import registry
from okeydocu.devices.brymen import info as bm877
from okeydocu.devices.pce import info as pce
from okeydocu.model import DeviceIdentity
from okeydocu.ui.instrument_booking import InstrumentBookingOverlay
from okeydocu.ui.task_card import TaskCard

import demo
from staging import LANG, breeze, connected_prime, go_live, save

SENSOR = DeviceIdentity("Example", "LYWSD03MMC", "00:00:5E:00:53:01", "pvvx 4.9",
                        name="Climate-01")  # a documentation address (RFC 7042)
NAME = {"en": "Lab", "de": "Labor"}  # what the instruments of the picture are called
TICKED = ("machine_inspection", "machine_electrical_test", "noise_declaration")


@pytest.fixture(autouse=True)
def own_drivers(monkeypatch):
    """Meters registered for a picture stay out of the next one."""
    registry.available_drivers()
    monkeypatch.setattr(registry, "_DRIVERS", dict(registry._DRIVERS))


def around(card) -> object:
    return card.card.geometry().adjusted(-24, -24, 24, 24)


def test_tasks(window, app, qtbot, monkeypatch):
    breeze()
    connected_prime(monkeypatch)
    ids = demo.plant(app, LANG)
    campaign = demo.open_campaign(app, ids, demo.WORDS[LANG]["now"], LANG)
    page = window.campaign
    window.resize(1560, 900)
    go_live(page, campaign, qtbot)
    card = TaskCard(app, campaign, page)
    for key in TICKED:
        card.boxes[key].setChecked(True)
    card._open()
    qtbot.wait(400)
    save(window, f"tasks-{LANG}", around(card))
    card._close()  # gone before the next card is taken
    qtbot.wait(300)

    app.service.book(campaign, "climate", SENSOR, beside=True)
    meter = bm877.save(DeviceIdentity("", "", "EX-0877", name=NAME[LANG]))
    app.service.book(campaign, bm877.KEY, bm877.identity_of(meter.port), beside=True)
    pce.METER.save(DeviceIdentity("", "", "EX-0428", name=NAME[LANG]))
    pce.CALIBRATOR.save(DeviceIdentity("", "", "EX-0043", name=NAME[LANG]))
    page.show_campaign(campaign)
    booking = InstrumentBookingOverlay(app, campaign, page)
    booking._open()
    qtbot.wait(400)
    save(window, f"instruments-booked-{LANG}", around(booking))
    booking._close()


def test_noise(window, app, qtbot):
    breeze()
    testprojects.prepare(app, "pce")
    campaign = app.service.campaigns()[0]["id"]
    page = window.campaign
    page.refresh()
    window.resize(1560, 900)
    page.show_campaign(campaign)
    qtbot.wait(500)
    save(window, f"noise-{LANG}")
