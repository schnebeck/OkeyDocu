# OkeyDocu - tests/test_noise_report.py
# Noise emission in the report, the site measured with a reference source, the seated workplace.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from datetime import datetime

import pytest
from PySide6.QtCore import QRectF
from PySide6.QtGui import QImage, QPainter

from okeydocu.campaign.acoustics import Room, reference_absorption
from okeydocu.campaign.areas import ELECTRICAL, NOISE_EMISSION
from okeydocu.devices import LiveReading
from okeydocu.l10n import tr
from okeydocu.model import MeterMeasurement, Parameter, Quantity, ResultValue, Verdict
from okeydocu.reporting.context import build_context
from okeydocu.reporting.nodes import Table
from okeydocu.reporting.noise_nodes import noise_nodes
from okeydocu.ui.site_overlays import REFERENCE, SiteCheckOverlay
from okeydocu.ui.test_object_workplace import workplace


@pytest.fixture
def noisy(app):
    owner = app.db.add_customer("Example Works")
    machine = app.db.add_asset(owner, "machine", "Press")
    place = app.db.add_asset(owner, "workplace", "Front", parent_id=machine)
    app.db.set_asset_features(place, {"source_near": "1.2", "source_far": "2.4"})
    created = app.service.create(machine, "Noise", "Inspector")
    app.service.book_area(created, NOISE_EMISSION)
    app.service.omit_area(created, ELECTRICAL, "Inspected in October")
    site = app.db.save_site("Bay 2", 6.0, 6.0, 2.5, ("top", "front"))
    app.db.add_site_check(site, "alpha", Room(6.0, 6.0, 2.5, ("top", "front")).absorption(0.15))
    app.service.choose_site(created, site)
    rows = (("spl_check", "l_cal", "94.0", ""), ("spl_background", "l_aeq", "49.8", ""),
            ("spl_workplace", "l_aeq", "58.3", "Full load"), ("spl_check", "l_cal", "94.1", ""))
    for minute, (function, key, level, state) in enumerate(rows):
        value = ResultValue(key, key, Quantity.parse(level + "dB"), Verdict.NOT_EVALUATED, "", "")
        found = MeterMeasurement(f"n{minute}", function, datetime(2026, 3, 2, 10, minute),
                                 Verdict.NOT_EVALUATED, results=(value,),
                                 parameters=(Parameter("operating_state", state),) if state
                                 else ())
        app.service.receive(created, LiveReading(found, datetime(2026, 3, 2, 10, minute)),
                            asset_id=place)
    return created


def test_the_report_carries_site_checks_result_and_the_areas_with_their_reasons(app, noisy):
    values = build_context(app.service, noisy)
    assert values["campaign"]["areas"] == ", ".join((
        tr("{area} (omitted: {reason})", area=tr("Electrical safety"),
           reason="Inspected in October"), tr("Noise emission")))
    tables = [node for node in noise_nodes(values) if isinstance(node, Table)]
    checks, result = tables
    assert len(checks.rows) == 2 and result.rows[0][1] == "Full load"
    assert values["verdict"] == tr("Noise emission determined")


def test_a_campaign_of_electrical_safety_alone_names_no_areas_and_no_noise(app):
    owner = app.db.add_customer("Example Works")
    machine = app.db.add_asset(owner, "machine", "Press")
    created = app.service.create(machine, "Inspection", "Inspector")
    values = build_context(app.service, created)
    assert values["campaign"]["areas"] == "" and values["noise"] is None
    assert noise_nodes(values) == []


def test_the_direct_method_gives_the_absorption_area_from_two_readings_of_one_source(qapp):
    assert reference_absorption([80.0] * 10, [75.0] * 10) == pytest.approx(46.49, abs=0.01)
    assert reference_absorption([74.0], [75.0]) is None
    card = SiteCheckOverlay(Room(6.0, 6.0, 2.5))
    card.how.setCurrentIndex(card.how.findData(REFERENCE))
    assert not card.ok_button.isEnabled()
    card.reference.setText("75 75,0 75")
    card.in_situ.setText("80; 80 80")
    assert card.absorption == pytest.approx(46.49, abs=0.01)
    assert card.details["radius_m"] == 2.0 and card.ok_button.isEnabled()


def test_a_seated_workplace_is_drawn_with_its_seat(qapp):
    image = QImage(700, 300, QImage.Format.Format_ARGB32)
    painter = QPainter(image)
    assert workplace(painter, QRectF(0, 0, 700, 300), ["seated"]) == {}
    painter.end()
