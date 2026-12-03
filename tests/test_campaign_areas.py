# OkeyDocu - tests/test_campaign_areas.py
# Inspection areas of a campaign: booked in, omitted with a reason, closed area by area.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import sqlite3
from datetime import date, datetime

import pytest

from okeydocu.campaign.areas import ELECTRICAL, NOISE_EMISSION, AreaInUse, BookedArea, \
    area_title
from okeydocu.campaign.seal import content
from okeydocu.l10n import tr
from okeydocu.model import Quantity, ResultValue, Verdict

CLOSED_AT = "2026-03-02T10:00:00"


@pytest.fixture
def machine(service):
    customer = service.db.add_customer("Example Works")
    return service.db.add_asset(customer, "machine", "Press")


@pytest.fixture
def campaign(service, machine):
    return service.create(machine, "Inspection", "Inspector")


def measure(service, campaign) -> None:
    value = ResultValue("riso", "RISO", Quantity.parse("200M\u03a9"), Verdict.PASSED, ">1M\u03a9", "")
    service.add_measurement(campaign, "riso", [value], datetime(2026, 3, 2, 9), Verdict.PASSED)


def test_a_campaign_covers_electrical_safety_alone_and_is_sealed_as_before(service, campaign):
    assert service.areas(campaign) == [BookedArea(ELECTRICAL)]
    alone = content(service.db, campaign, CLOSED_AT)
    service.book_area(campaign, NOISE_EMISSION)
    assert [area.key for area in service.areas(campaign)] == [ELECTRICAL, NOISE_EMISSION]
    service.release_area(campaign, NOISE_EMISSION)
    assert service.db.query("SELECT * FROM campaign_areas") == []
    assert content(service.db, campaign, CLOSED_AT) == alone


def test_a_booked_area_holds_back_the_closing_until_it_is_measured_or_omitted(service, campaign):
    measure(service, campaign)
    service.book_area(campaign, NOISE_EMISSION)
    assert service.blockers(campaign) == [
        tr("{area}: nothing measured yet", area=area_title(NOISE_EMISSION))]
    with pytest.raises(ValueError):
        service.omit_area(campaign, NOISE_EMISSION, "  ")
    service.omit_area(campaign, NOISE_EMISSION, "No workplace at the machine")
    assert service.blockers(campaign) == []
    assert b"No workplace at the machine" in content(service.db, campaign, CLOSED_AT)


def test_an_area_with_measurements_stays_and_the_last_area_stays(service, campaign):
    measure(service, campaign)
    service.book_area(campaign, NOISE_EMISSION)
    with pytest.raises(AreaInUse):
        service.omit_area(campaign, ELECTRICAL, "Not wanted")
    with pytest.raises(AreaInUse):
        service.release_area(campaign, ELECTRICAL)
    service.omit_area(campaign, NOISE_EMISSION, "Later")
    service.resume_area(campaign, NOISE_EMISSION)
    service.release_area(campaign, NOISE_EMISSION)
    with pytest.raises(AreaInUse):
        service.release_area(campaign, ELECTRICAL)


def test_only_a_campaign_that_inspected_electrical_safety_starts_its_interval(service, machine):
    first = service.create(machine, "First", "Inspector")
    measure(service, first)
    service.close(first)
    later = service.create(machine, "Noise only", "Inspector")
    service.book_area(later, NOISE_EMISSION)
    service.omit_area(later, NOISE_EMISSION, "Example")
    service.omit_area(later, ELECTRICAL, "Inspected last month")
    service.close(later)
    service.db.connection.execute("DROP TRIGGER IF EXISTS campaign_no_reopen")
    service.db.execute("UPDATE campaigns SET closed_at=? WHERE id=?", "2025-01-10T09:00:00", first)
    service.db.execute("UPDATE campaigns SET closed_at=? WHERE id=?", "2025-12-01T09:00:00", later)
    due, = service.due_inspections(today=date(2026, 1, 1))
    assert (due.last_campaign, due.due) == (first, date(2026, 1, 10))


def test_the_areas_of_a_closed_campaign_are_part_of_the_record(service, campaign):
    measure(service, campaign)
    service.book_area(campaign, NOISE_EMISSION)
    service.omit_area(campaign, NOISE_EMISSION, "Example")
    service.close(campaign)
    with pytest.raises(sqlite3.DatabaseError):
        service.resume_area(campaign, NOISE_EMISSION)
