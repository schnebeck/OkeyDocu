# OkeyDocu - okeydocu/testprojects/pce.py
# l10n: de
# The test project of noise measurement: a sound level meter and its calibrator read by eye.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""The invented plant of `plant.py`, its press given a reference box and a workplace in front
of it, a measuring site qualified by the approximate method, and a campaign of noise emission
under way: electrical safety omitted, the calibrator booked beside the meter, the check before
the series taken, the background noise and three readings at the workplace stored. The check
after the series and the sound power are left to be tried with the guides. Meter and
calibrator are invented ones, registered as read by eye."""

from __future__ import annotations

import uuid
from datetime import date, datetime, timedelta

from ..campaign.acoustics import Room
from ..campaign.areas import ELECTRICAL
from ..devices import LiveReading
from ..devices.manual_known import registered
from ..devices.pce import info
from ..l10n import current
from ..model import DeviceIdentity, MeterMeasurement, Parameter, Quantity, ResultValue, Verdict
from . import plant

METER, CALIBRATOR = "DEMO-0428", "DEMO-0043"
WORDS = {
    "en": dict(workplace="Operator side, front", site="Test bay 2", hall="North hall",
               campaign="Noise emission 2026", state="Full load",
               omitted="Inspected in the annual round", empty="empty, gates shut"),
    "de": dict(workplace="Bedienseite vorn", site="Versuchsfeld, Platz 2", hall="Halle Nord",
               campaign="Geräuschemission 2026", state="Volllast",
               omitted="Geprüft in der Jahresprüfung", empty="leer, Tore zu"),
}
# Background noise, then the level at the workplace with its peak, as read off the meter.
READINGS = (("spl_background", "56.1", ""), ("spl_background", "55.4", ""),
            ("spl_background", "56.0", ""), ("spl_workplace", "77.9", "98.2"),
            ("spl_workplace", "78.4", "99.0"), ("spl_workplace", "77.6", "97.5"))


def prepare(context) -> None:
    context.service.key_store = None  # invented records are sealed without the real key
    if not registered(info.METER_KEY):
        info.METER.save(DeviceIdentity("", "", METER, calibrated_on=date(2026, 2, 3),
                                       recalibration_due=date(2027, 2, 3), name="Demo"))
    if not registered(info.CALIBRATOR_KEY):
        info.CALIBRATOR.save(DeviceIdentity("", "", CALIBRATOR, calibrated_on=date(2026, 2, 3),
                                            recalibration_due=date(2027, 2, 3), name="Demo"))
    if not context.db.customers():
        lay_out(context)


def lay_out(context) -> dict[str, int]:
    lang = current() if current() in WORDS else "en"
    words = WORDS[lang]
    ids = plant.plant(context, lang)
    db, service = context.db, context.service
    features = db.asset_features(ids["machine"])
    db.set_asset_features(ids["machine"], {**features, "box_l1": "2.4", "box_l2": "1.6",
                                           "box_l3": "2.2", "placement": "free-standing",
                                           "noise_distance": "1"})
    customer = db.asset(ids["machine"])["customer_id"]
    ids["workplace"] = db.add_asset(customer, "workplace", words["workplace"], ids["machine"])
    db.set_asset_features(ids["workplace"], {"posture": "standing", "source_near": "0.8",
                                             "source_far": "1.9"})
    bay = Room(8.0, 6.0, 4.0)
    ids["site"] = db.save_site(words["site"], bay.length, bay.width, bay.height)
    db.add_site_check(ids["site"], "alpha", bay.absorption(0.15), words["empty"],
                      details={"alpha": 0.15})
    hall = db.save_site(words["hall"], 30.0, 18.0, 7.0)
    db.add_site_check(hall, "alpha", Room(30.0, 18.0, 7.0).absorption(0.20),
                      details={"alpha": 0.20})
    campaign = plant.open_campaign(context, ids, words["campaign"], lang, info.METER_KEY,
                                   info.METER.identity_of(METER))
    service.book(campaign, info.CALIBRATOR_KEY, info.CALIBRATOR.identity_of(CALIBRATOR),
                 beside=True)
    service.choose_tasks(campaign, {"noise_declaration"})  # books its area
    service.omit_area(campaign, ELECTRICAL, words["omitted"])
    service.choose_site(campaign, ids["site"])
    start = datetime.combine(datetime.now().date(), datetime.min.time()) + timedelta(hours=9)
    _read(service, campaign, ids["workplace"], "spl_check", [("l_cal", "94.0")], start)
    for number, (function, level, peak) in enumerate(READINGS, 1):
        values = [("l_aeq", level), ("t_meas", "30")] + ([("l_cpeak", peak)] if peak else [])
        state = (Parameter("operating_state", words["state"]),) \
            if function == "spl_workplace" else ()
        _read(service, campaign, ids["workplace"], function, values,
              start + timedelta(minutes=5 * number), state)
    return {**ids, "campaign": campaign}


def _read(service, campaign: int, place: int, function: str, values: list[tuple[str, str]],
          moment: datetime, parameters: tuple = ()) -> None:
    """A reading as the read form stores it: typed in, filed as the meter's."""
    units = {"t_meas": "s"}
    results = tuple(ResultValue(key, key, Quantity.parse(text + units.get(key, "dB")),
                                Verdict.NOT_EVALUATED, "", "") for key, text in values)
    reading = MeterMeasurement(str(uuid.uuid4()), function, moment, Verdict.NOT_EVALUATED,
                               results=results, parameters=parameters)
    service.receive(campaign, LiveReading(reading, moment), place)
