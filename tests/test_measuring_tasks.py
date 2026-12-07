# OkeyDocu - tests/test_measuring_tasks.py
# Measuring tasks: the catalogue, what choosing a task brings, and how far a task has come.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from datetime import datetime

import pytest

from okeydocu.campaign import task_catalog
from okeydocu.campaign.areas import ELECTRICAL, NOISE_EMISSION
from okeydocu.campaign.measuring_tasks import DONE, NEXT, NOT_DUE, OPEN, TaskBegun
from okeydocu.campaign.seal import content
from okeydocu.campaign.task_catalog import FIXED, PLUG, parse_catalogue
from okeydocu.model import Quantity, ResultValue, Verdict

CLOSED_AT = "2026-03-02T10:00:00"
TWO_ROLES = """
roles:
  maker:
    title: Maker
    purpose: Builds it
    scope:
      plug: At the plug.
      fixed: At the terminals.
  keeper:
    title: Keeper
  nobody:
    title: Nobody
tasks:
- {key: look, role: maker, title: Look at it, basis: "X 1: 2", area: electrical,
   plan: machine_inspection}
- {key: listen, role: keeper, title: Listen to it, area: noise_emission,
   functions: [spl_check, {function: spl_power, when: sound_power_due}]}
"""


@pytest.fixture
def campaign(service):
    service.seed_plans()
    customer = service.db.add_customer("Example Works")
    return service.create(service.db.add_asset(customer, "machine", "Press"), "Inspection",
                          "Inspector")


def read(service, campaign, function: str, key: str = "l_aeq", value: str = "70.0") -> None:
    found = ResultValue(key, key, Quantity.parse(value), Verdict.NOT_EVALUATED, "", "")
    service.add_measurement(campaign, function, [found], datetime(2026, 3, 2, 9))


def states(service, campaign, key: str = "noise_declaration") -> list[str]:
    task = task_catalog.catalogue().task(key)
    return [step.state for step in service.task_steps(campaign, task)]


def test_a_role_is_offered_once_a_task_names_it():
    found = parse_catalogue(TWO_ROLES)
    assert [role.key for role in found.offered_roles()] == ["maker", "keeper"]
    assert [task.key for task in found.tasks_of("keeper")] == ["listen"]
    assert found.role("maker").scope_for(PLUG) == "At the plug."
    assert found.role("maker").scope_for(FIXED) == "At the terminals."
    assert found.role("keeper").scope_for(PLUG) == ""
    assert found.task("listen").functions[1].when == "sound_power_due"


def test_every_task_of_the_shipped_catalogue_can_be_brought(service, campaign):
    found = task_catalog.catalogue()
    plans = {plan.key for plan in service.plans()}
    assert found.offered_roles()
    for task in found.tasks:
        assert found.role(task.role) is not None, task.key
        assert task.area in (ELECTRICAL, NOISE_EMISSION), task.key
        assert bool(task.plan) != bool(task.functions), task.key
        assert not task.plan or task.plan in plans, task.key


def test_a_task_brings_its_plan_and_its_area(service, campaign):
    service.choose_tasks(campaign, {"machine_inspection", "noise_declaration"})
    chosen = service.chosen_tasks(campaign)
    assert [found.task.key for found in chosen] == ["machine_inspection", "noise_declaration"]
    plan = service.task_plan(chosen[0].task)
    assert chosen[0].block.total == len(plan.steps)
    assert chosen[1].block is None
    assert [area.key for area in service.areas(campaign)] == [ELECTRICAL, NOISE_EMISSION]
    assert b"noise_declaration" in content(service.db, campaign, CLOSED_AT)


def test_a_task_goes_as_it_came(service, campaign):
    before = content(service.db, campaign, CLOSED_AT)
    service.choose_tasks(campaign, {"machine_inspection", "noise_declaration"})
    service.choose_tasks(campaign, set())
    assert service.chosen_tasks(campaign) == []
    assert service.plan_blocks(campaign) == []
    assert content(service.db, campaign, CLOSED_AT) == before


def test_an_omitted_area_is_taken_up_again_by_its_task(service, campaign):
    service.book_area(campaign, NOISE_EMISSION)
    service.omit_area(campaign, NOISE_EMISSION, "No workplace at the machine")
    service.choose_tasks(campaign, {"noise_declaration"})
    assert service.performs(campaign, NOISE_EMISSION)


def test_a_task_something_was_measured_for_stays(service, campaign):
    service.choose_tasks(campaign, {"machine_inspection", "noise_declaration"})
    read(service, campaign, "spl_background")
    with pytest.raises(TaskBegun):
        service.choose_tasks(campaign, set())
    assert len(service.chosen_tasks(campaign)) == 2  # nothing was dropped on the way
    service.choose_tasks(campaign, {"noise_declaration"})
    assert [found.task.key for found in service.chosen_tasks(campaign)] == ["noise_declaration"]


def test_an_answered_plan_keeps_its_task(service, campaign):
    service.choose_tasks(campaign, {"machine_inspection"})
    block = service.chosen_tasks(campaign)[0].block
    service.answer_step(block.step_ids[0], "yes")
    with pytest.raises(TaskBegun):
        service.choose_tasks(campaign, set())


def test_removing_the_plan_takes_its_task_along(service, campaign):
    service.choose_tasks(campaign, {"machine_inspection"})
    service.remove_plan(campaign, service.plan_blocks(campaign)[0])
    assert service.chosen_tasks(campaign) == []


def test_the_first_function_nothing_was_measured_of_is_next(service, campaign):
    service.choose_tasks(campaign, {"noise_declaration"})
    assert states(service, campaign) == [NEXT, OPEN, OPEN, OPEN, OPEN]
    read(service, campaign, "spl_check", "l_cal", "94.0")
    assert states(service, campaign) == [OPEN, NEXT, OPEN, OPEN, OPEN]
    read(service, campaign, "spl_check", "l_cal", "94.0")
    assert states(service, campaign)[0] == DONE


def test_a_function_is_left_out_once_its_condition_says_so(service, campaign, monkeypatch):
    from okeydocu.campaign import measuring_tasks
    service.choose_tasks(campaign, {"noise_declaration"})
    for function in ("spl_check", "spl_background", "spl_workplace"):
        read(service, campaign, function)
    monkeypatch.setitem(measuring_tasks.CONDITIONS, "sound_power_due", lambda *_: None)
    assert states(service, campaign) == [OPEN, DONE, DONE, NEXT, OPEN]
    monkeypatch.setitem(measuring_tasks.CONDITIONS, "sound_power_due", lambda *_: False)
    assert states(service, campaign) == [NEXT, DONE, DONE, NOT_DUE, NOT_DUE]
    monkeypatch.setitem(measuring_tasks.CONDITIONS, "sound_power_due", lambda *_: True)
    assert states(service, campaign) == [OPEN, DONE, DONE, NEXT, OPEN]
    read(service, campaign, "spl_power")
    monkeypatch.setitem(measuring_tasks.CONDITIONS, "sound_power_due", lambda *_: False)
    assert states(service, campaign)[4] == DONE  # measured all the same
