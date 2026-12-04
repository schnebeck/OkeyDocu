# OkeyDocu - tests/test_noise_report.py
# Noise emission in the report, the site measured with a reference source, the seated workplace.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import math
from datetime import datetime

import pytest
from PySide6.QtCore import QRectF
from PySide6.QtGui import QImage, QPainter

from okeydocu.campaign.acoustics import Room, reference_absorption
from okeydocu.campaign.areas import ELECTRICAL, NOISE_EMISSION
from okeydocu.campaign.noise_declaration import declared_rows, manual_sentences, whole
from okeydocu.campaign.noise_summary import power_lines
from okeydocu.reporting.template import parse_template, shipped_template_text
from okeydocu.campaign.power_eval import power_results
from okeydocu.campaign.power_surface import CORNER, WALL, Surface
from okeydocu.devices import LiveReading
from okeydocu.l10n import tr
from okeydocu.model import MeterMeasurement, Parameter, Quantity, ResultValue, Verdict
from okeydocu.reporting.context import build_context
from okeydocu.reporting.nodes import Table
from okeydocu.reporting.noise_nodes import declaration_nodes, noise_nodes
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


def test_the_measurement_surface_follows_the_formulas_of_en_iso_3746():
    free = Surface(3.8, 2.4, 2.4)
    a, b, c = 2.9, 2.2, 3.4
    assert free.area == pytest.approx(4 * (a * b + b * c + c * a)) and len(free.positions()) == 20
    wall = Surface(3.8, 2.4, 2.4, 1.0, WALL)  # 2.4 deep from the wall
    a, b = 0.5 * 2.4 + 0.5, 0.5 * 3.8 + 1.0
    assert wall.area == pytest.approx(2 * (2 * a * b + b * c + 2 * c * a))
    corner = Surface(3.8, 2.4, 2.4, 1.0, CORNER)
    a, b = 0.5 * 3.8 + 0.5, 0.5 * 2.4 + 0.5
    assert corner.area == pytest.approx(2 * (2 * a * b + b * c + c * a))
    assert {found.face for found in corner.positions()} == {"front", "right", "top"}


def power(app, campaign, machine, function, level, state="Full load"):
    for number in range(1, 21):
        value = ResultValue("l_aeq", "L_Aeq", Quantity.parse(f"{level}dB"),
                            Verdict.NOT_EVALUATED, "", "")
        parameters = (Parameter("position", str(number)),) + (
            (Parameter("operating_state", state),) if function == "spl_power" else ())
        found = MeterMeasurement(f"{function}{number}", function,
                                 datetime(2026, 3, 2, 11, number), Verdict.NOT_EVALUATED,
                                 results=(value,), parameters=parameters)
        app.service.receive(campaign, LiveReading(found, datetime(2026, 3, 2, 11, number)),
                            asset_id=machine)


def test_the_sound_power_needs_k2_up_to_7_db_and_follows_en_iso_3746(app, noisy):
    machine = app.service.campaign(noisy)["asset_id"]
    app.db.set_asset_features(machine, {"box_l1": "3.8", "box_l2": "2.4", "box_l3": "2.4"})
    power(app, noisy, machine, "spl_power_background", 70)
    power(app, noisy, machine, "spl_power", 80)
    found, = power_results(app.service, noisy)
    assert found.level == pytest.approx(80.0) and found.k1 == pytest.approx(0.458, abs=0.001)
    assert found.k2 == pytest.approx(8.46, abs=0.01) and not found.valid  # the bay of the sheet
    assert any("3746" in line for line in power_lines(app.service, noisy))
    hall = app.db.save_site("Hall", 20.0, 12.0, 8.0)
    app.db.add_site_check(hall, "alpha", 200.0)
    app.service.choose_site(noisy, hall)
    found, = power_results(app.service, noisy)
    assert found.valid and found.power == pytest.approx(
        80 - found.k1 - 10 * math.log10(1 + 4 * 94.88 / 200) + 10 * math.log10(94.88), abs=0.01)


def test_a_workplace_above_80_db_asks_for_the_sound_power(app, noisy):
    place = app.db.query("SELECT id FROM assets WHERE kind='workplace'")[0]["id"]
    value = ResultValue("l_aeq", "L_Aeq", Quantity.parse("95dB"), Verdict.NOT_EVALUATED, "", "")
    loud = MeterMeasurement("loud", "spl_workplace", datetime(2026, 3, 2, 10, 30),
                            Verdict.NOT_EVALUATED, results=(value,),
                            parameters=(Parameter("operating_state", "Full load"),))
    app.service.receive(noisy, LiveReading(loud, datetime(2026, 3, 2, 10, 30)), asset_id=place)
    assert tr("Noise emission: LpA above 80 dB(A), the sound power LWA is missing") in \
        app.service.blockers(noisy)


def test_the_declaration_rounds_to_whole_decibels_and_says_only_what_applies(app, noisy):
    rows = declared_rows(app.service, noisy)
    assert rows[0][:3] == ["LpA", "Front", "Full load"] and rows[0][5] == "\u2264 70 dB(A)"
    sentences = manual_sentences(app.service, noisy)
    assert tr("The A-weighted emission sound pressure level at the workplace does not exceed"
              " 70 dB(A).") in sentences
    assert tr("The sound power level need not be declared: LpA at the workplace does not"
              " exceed 80 dB(A).") in sentences
    assert whole(54.5) == 55 and whole(54.49) == 54
    nodes = declaration_nodes(build_context(app.service, noisy))
    assert any(isinstance(node, Table) for node in nodes)


def test_the_declaration_template_is_shipped_and_valid():
    template = parse_template(shipped_template_text("noise_declaration.yaml"))
    assert any(block["type"] == "declaration" for block in template["blocks"])


def test_a_seated_workplace_is_drawn_with_its_seat(qapp):
    image = QImage(700, 300, QImage.Format.Format_ARGB32)
    painter = QPainter(image)
    assert workplace(painter, QRectF(0, 0, 700, 300), ["seated"]) == {}
    painter.end()
