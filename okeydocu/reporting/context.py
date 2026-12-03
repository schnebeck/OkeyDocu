# OkeyDocu - okeydocu/reporting/context.py
# Collects everything a report may show into one plain data structure.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

from ..campaign.line_conductors import ConductorBook
from ..campaign.photo_view import PhotoView
from ..campaign.service import MANUAL, CampaignService
from ..devices import driver_info, is_simulated, setting_words
from ..l10n import N_, in_language, tr
from ..model import (
    SIGHT_CHECK_FUNCTION,
    MeterMeasurement,
    Parameter,
    Verdict,
    conductor_of,
)
from ..vocabulary import function_markup
from .attached import Attached, places, sort_attached
from .conditions import conditions_text
from .context_texts import (
    campaign_signature,
    clock_summary,
    company_context,
    date_text,
    days_text,
    signing_day,
)
from .language import day
from .levels import asset_features, structure_levels
from .measurement_words import said_settings
from .nodes import Markup

VERDICT_TEXT = {
    Verdict.PASSED: N_("passed"),
    Verdict.FAILED: N_("failed"),
    Verdict.NOT_EVALUATED: N_("not evaluated"),
}

@dataclass
class ReportMeasurement:
    data: MeterMeasurement
    local_time: datetime
    photos: list[Path] = field(default_factory=list)
    photo_notes: dict = field(default_factory=dict)  # path text: role, marks and view
    manual: bool = False  # typed in, not read from an instrument
    edited: bool = False  # something other than the reading was overwritten
    attached: Attached = field(default_factory=Attached)
    settings: list[tuple[str, str]] = field(default_factory=list)  # name and value, in words
    place_id: int | None = None  # the element of the installation it was taken at
    point: str = ""  # the step of the plan it was taken for
    hint: str = ""  # how to measure here; printed beneath its photos marked as a notice


@dataclass
class ReportStep:
    title: str
    function: str
    status: str
    note: str
    measurements: list[ReportMeasurement] = field(default_factory=list)
    question: bool = False  # of an inspection, not a measurement
    plan: str = ""  # the test plan the step belongs to, by name; a point of a repeat has none

    @property
    def left_out(self) -> bool:
        """Skipped with its reason: listed with it, and not held against the result."""
        return self.status == "skipped" and bool(self.note)


def overall_verdict(steps: list[ReportStep]) -> str:
    """Summarise honestly: a step still open or left empty is not a pass. A step skipped
    with its reason leaves the result as it is; without anything judged there is no pass."""
    verdicts = [m.data.verdict for step in steps for m in step.measurements]
    if Verdict.FAILED in verdicts:
        return tr("Failed")
    complete = bool(verdicts) and all(
        s.left_out or (s.status == "done" and s.measurements) for s in steps
    )
    if complete and all(v is Verdict.PASSED for v in verdicts):
        return tr("Passed")
    return tr("Not completely tested")


def _add_answers(steps: list[ReportStep], title: str, measured: list) -> None:
    """Answers in a row form one table under the name of their plan."""
    last = steps[-1] if steps else None
    if last and last.function == SIGHT_CHECK_FUNCTION and last.title == title:
        last.measurements.extend(measured)
    else:
        steps.append(ReportStep(in_language(title), SIGHT_CHECK_FUNCTION, "done", "", measured,
                                plan=in_language(title)))


def _point_title(service: CampaignService, step, title: str) -> str:
    """A point left out names where and between which conductors it was to be taken."""
    where = service.place_path(step.asset_id) if step.asset_id is not None else ""
    conductor = conductor_of(Parameter(*item) for item in step.parameters)
    return " · ".join(part for part in (title, where, conductor) if part)


def device_fields(identity, last_day, driver: str = "") -> dict:
    """What a report tells of one instrument: `name` is what its owner calls it, else what
    its driver calls it; `calibration` says when its readings serve for information only."""
    info = driver_info(driver) if driver else None
    return {
        "name": identity.name or (tr(info.label) if info else ""),
        "calibration": tr("not calibrated, values for information")
        if info is not None and not info.calibrated else "",
        "accuracy": tr(info.accuracy) if info is not None and info.accuracy else "",
        "manufacturer": identity.manufacturer,
        "model": identity.model,
        "serial_no": identity.serial_no,
        "firmware": identity.firmware,
        "calibrated_on": day(identity.calibrated_on),
        "recalibration_due": day(identity.recalibration_due),
        "overdue": identity.calibration_overdue(last_day),
    }


def build_context(service: CampaignService, campaign_id: int) -> dict:
    campaign = service.campaign(campaign_id)
    asset = service.db.asset(campaign["asset_id"])
    customer = service.db.customer(asset["customer_id"])
    identity = service.identity(campaign_id)
    words = setting_words(service.db)

    def load(row) -> ReportMeasurement:
        attached = sort_attached(service, service.attachments(campaign_id, measurement_id=row["id"]))
        notes = {
            str(service.photo_path(photo["campaign_id"], photo["file_name"])):
                (photo["role"], service.photo_marks(photo["id"]),
                 PhotoView.stored(photo["rotation"], photo["crop"]))
            for photo in service.photos_of(row["id"])
        }
        data = service.load_measurement(row)
        return ReportMeasurement(
            data,
            datetime.fromisoformat(row["local_time"]),
            service.photo_paths(row["id"]) + attached.images,
            notes,
            manual=row["source"] == MANUAL,
            # Who measured is registered, but it says nothing about the result.
            edited=any(c["field"] != "operator" for c in service.measurement_changes(row["id"])),
            attached=attached,
            settings=said_settings(words, data.parameters),
            place_id=row["asset_id"],
            hint=row["hint"],
        )

    # Readings between conductors the test point lacks are not applicable and not reported.
    book = ConductorBook(service.db)
    steps = []
    loose: dict[str, list[ReportMeasurement]] = {}
    for row in service.steps(campaign_id):
        plan_step = service.plan_step(row)
        repeat = bool(plan_step.origin)  # a point of a repeat or a template
        measured = [load(m) for m in service.measurements(campaign_id, row["id"])
                    if not book.omitted(m)]
        if plan_step.kind == "note":
            continue
        if plan_step.kind == "check" and row["status"] == "done":
            _add_answers(steps, plan_step.run or row["plan_title"], measured)
            continue
        # A repeat inspection reads like any other: its points are grouped by what was
        # measured; only one left out stands on its own, with its reason.
        if repeat and row["status"] == "done":
            loose.setdefault(plan_step.function, []).extend(measured)
            continue
        title = in_language(plan_step.title)
        if repeat:
            title = _point_title(service, plan_step, title)
        for measurement in measured:
            measurement.point = title
        plan = "" if repeat else in_language(plan_step.run or row["plan_title"])
        steps.append(ReportStep(title, plan_step.function, row["status"], row["note"], measured,
                                plan_step.kind == "check", plan))

    # Without a plan, measurements are simply grouped by what was measured.
    for row in service.open_measurements(campaign_id):
        if not book.omitted(row):
            loose.setdefault(row["function"], []).append(load(row))
    for function, measured in loose.items():
        title = Markup(function_markup(function))
        steps.append(ReportStep(title, function, "done", "", measured))

    measured = [m for step in steps for m in step.measurements]
    # The test is dated by its measurements; the instrument has to be calibrated on its last day.
    first_day, last_day = service.test_days(campaign_id)
    return {
        **company_context(service.db.company()),
        "customer": dict(customer),
        "asset": {**dict(asset), "kind_text": service.db.kind_labels().get(asset["kind"], ""),
                  "basis": service.db.test_basis(asset["id"])[1],
                  "features": asset_features(service.db, asset)},
        "campaign": {
            "title": campaign["title"],
            "tester": campaign["tester"],
            "department": campaign["department"],
            "contact": campaign["contact"],
            "contact_phone": campaign["contact_phone"],
            "contact_email": campaign["contact_email"],
            "cost_center": campaign["cost_center"],
            "job_number": campaign["job_number"],
            "signature": campaign_signature(service.db, campaign),
            "plan": campaign["plan_title"],
            "uuid": campaign["uuid"],
            "started": date_text(campaign["tested_at"]),
            "date": days_text(first_day, last_day),
            "closed": date_text(campaign["closed_at"]),
            "clock_offset_s": round(campaign["clock_offset_s"]),
            "clock_summary": clock_summary(
                campaign, service.clock_checks(campaign_id),
                [row["clock_offset_s"] for row in service.measurements(campaign_id)]),
            "seal": campaign["seal"],
            "conditions": conditions_text(service, campaign_id, {
                booked.identity.serial_no: booked.identity.name or booked.identity.model
                for booked in service.instruments(campaign_id) if booked.identity}),
            "simulated": any(is_simulated(booked.driver)
                             for booked in service.instruments(campaign_id)),
            "draft": campaign["status"] == "open",
        },
        "device": device_fields(identity, last_day),
        "devices": [device_fields(booked.identity, last_day, booked.driver)
                    for booked in service.instruments(campaign_id) if booked.identity],
        "steps": steps,
        "report": {"date": day(signing_day(campaign))},
        "structure": structure_levels(service, campaign["asset_id"], measured),
        "places": places(service, campaign_id),
        "verdict": overall_verdict(steps),
        "verdict_tone": {tr("Passed"): "passed", tr("Failed"): "failed"}.get(
            overall_verdict(steps), ""),
    }
