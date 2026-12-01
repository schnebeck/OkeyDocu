# OkeyDocu - tests/test_weathermeter.py
# The WEATHERmeter: its packet, its list of meters, its readings and its place in the search.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import struct
from datetime import datetime

import pytest

from okeydocu.devices import registry
from okeydocu.devices.climate.driver import measurement
from okeydocu.devices.climate.known import KnownSensor, known_sensors, remember
from okeydocu.devices.weathermeter import info, protocol
from okeydocu.devices.weathermeter.driver import WeatherMeter
from okeydocu.l10n import tr
from okeydocu.ui.sensor_enrolment import SensorEnrolmentOverlay

METER, BOX = "00:00:5E:00:53:10", "00:00:5E:00:53:11"  # documentation addresses


def packet(wind_mm_s=2760, tenths=253, humidity=35, pressure=10202) -> bytes:
    return struct.pack("<HhhhhHHH", wind_mm_s, -105, -101, 34, tenths, humidity, pressure, 0)


def test_a_packet_gives_wind_temperature_humidity_and_pressure():
    reading = protocol.readings(packet())
    assert (reading.wind, reading.temperature, reading.humidity, reading.pressure) == \
        (2.76, 25.3, 35.0, 1020.2)
    assert protocol.readings(packet(tenths=-52)).temperature == -5.2
    assert protocol.readings(b"\x00" * 8) is None
    assert protocol.battery(b"\x64").battery_pct == 100


def test_the_meter_is_known_by_its_name():
    assert protocol.is_meter("TE-WEM-01 042") and not protocol.is_meter("Box 7")


def test_a_reading_with_wind_and_pressure_is_stored_with_both():
    taken = measurement(protocol.readings(packet()), datetime(2026, 3, 2, 9, 0))
    values = {value.key: value.quantity.raw for value in taken.results}
    assert values["p_air"] == "1020.2hPa" and values["v_wind"] == "2.76m/s"


def test_each_model_keeps_its_own_list(monkeypatch, tmp_path):
    monkeypatch.setenv("OKEYDOCU_DATA", str(tmp_path))
    remember(KnownSensor(BOX, "Box 7", "bthome"))
    remember(KnownSensor(METER, "Meter 3", "weathermeter", "Example", "TE-WEM-01"),
             file=info.FILE)
    assert [sensor.name for sensor in known_sensors()] == ["Box 7"]
    assert [found.port for found in info.find()] == [METER]
    assert info.enrolled(METER) and not info.enrolled(BOX)
    assert info.identity_of(METER).name == "Meter 3"


def test_the_meter_settles_and_measures_from_what_it_was_sent(monkeypatch):
    clock = [100.0]
    monkeypatch.setattr("okeydocu.devices.weathermeter.driver.time.monotonic", lambda: clock[0])
    meter = WeatherMeter(METER)
    for second in range(70):  # tenths flicker by one while the air stands
        clock[0] += 1.0
        meter._heard(protocol.readings(packet(tenths=253 + second % 2)))
    meter._heard(protocol.battery(b"\x5a"))
    reading, age, left = meter.latest()
    assert left == 0 and reading.battery_pct == 90
    assert meter.take().function == "ambient"


def test_pointing_out_a_meter_held_open_needs_no_connection():
    meter = WeatherMeter(METER)
    meter.linked = True
    assert meter.point_out() == tr("The meter chosen blinks fast while the program is"
                                   " connected to it.")


class Heard:
    """An advertisement as BlueZ reports it, invented."""

    def __init__(self, address, name, service_data=None):
        self.address, self.name, self.rssi = address, name, -60
        self.service_data = service_data or {}


def test_one_search_recognises_the_sensors_of_every_model(window, qtbot, monkeypatch):
    adverts = [Heard(BOX, "Box 7", {0xFCD2: bytes.fromhex("4000b20164025308039b0e")}),
               Heard(METER, "TE-WEM-01 042"), Heard("00:00:5E:00:53:12", "Kettle")]

    class Radio:
        def listen(self, seconds, stopped):
            return iter(adverts)

        def close(self):
            pass
    monkeypatch.setattr("okeydocu.devices.sensor_search.Bluez", Radio)
    sensors = [registry.driver_info(key) for key in ("climate", "weathermeter")]
    card = SensorEnrolmentOverlay(sensors, window)
    card.search()
    qtbot.waitUntil(lambda: card.sensors.count() == 2, timeout=5000)
    rows = sorted(card.sensors.item(row).text() for row in range(card.sensors.count()))
    assert len(rows) == 2 and any(tr("WEATHERmeter") in row for row in rows)


@pytest.fixture(autouse=True)
def no_radio(monkeypatch):
    """No test reaches for Bluetooth."""
    monkeypatch.setattr("okeydocu.devices.weathermeter.driver.Bluez", None)
