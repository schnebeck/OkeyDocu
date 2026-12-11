# OkeyDocu - tests/test_plan_release.py
# A draft test plan worked off in a campaign is released from there.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import pytest
from PySide6.QtWidgets import QMessageBox

from okeydocu.campaign.plan import parse_plan, says_draft, without_draft
from okeydocu.store import CampaignClosed

TRIAL = """
key: trial
released: false
title: Trial list
steps:
  - {key: a, kind: check, title: "Cover in place?"}
  - {key: b, kind: check, title: "Marking readable?"}
"""
PROVEN = TRIAL.replace("released: false", "released: true").replace("trial", "proven") \
    .replace("Trial list", "Proven list")


def stored(service, key: str):
    return parse_plan(next(row["body"] for row in service.db.plans() if row["key"] == key))


def answered(service, campaign: int, index: int = 0):
    for step_id in service.plan_blocks(campaign)[index].step_ids:
        service.answer_step(step_id, "yes")
    return service.plan_blocks(campaign)[index]


@pytest.fixture
def campaign(service, asset_id):
    service.db.save_plan("trial", "Trial list", TRIAL)
    service.db.save_plan("proven", "Proven list", PROVEN)
    campaign = service.create(asset_id, "Check", "Tester", parse_plan(TRIAL))
    service.assign_plan(campaign, parse_plan(PROVEN))
    return campaign


def test_only_a_draft_that_is_worked_off_can_be_released(service, campaign):
    draft, proven = service.plan_blocks(campaign)
    assert says_draft(draft.title) and not says_draft(proven.title)
    assert not service.releasable(campaign, draft)
    assert service.releasable(campaign, answered(service, campaign))
    assert not service.releasable(campaign, answered(service, campaign, 1))


def test_releasing_takes_the_mark_off_the_campaign_and_releases_the_plan(service, campaign):
    block = answered(service, campaign)
    assert service.release_plan(campaign, block) is True
    assert service.plan_blocks(campaign)[0].title == "Trial list"
    assert not says_draft(service.campaign(campaign)["plan_title"])
    assert "Trial list" in service.campaign(campaign)["plan_title"]
    assert stored(service, "trial").released
    assert stored(service, "trial").label == "Trial list"


def test_an_unfinished_draft_stays_one(service, campaign):
    block = service.plan_blocks(campaign)[0]
    assert service.release_plan(campaign, block) is False
    assert says_draft(service.plan_blocks(campaign)[0].title)
    assert not stored(service, "trial").released


def test_a_plan_changed_since_stays_a_draft(service, campaign):
    changed = TRIAL + '  - {key: c, kind: check, title: "Earth bar reachable?"}\n'
    service.db.save_plan("trial", "Trial list", changed)
    block = answered(service, campaign)
    assert service.release_plan(campaign, block) is False
    assert not says_draft(service.plan_blocks(campaign)[0].title)
    assert not stored(service, "trial").released


def test_a_plan_that_names_itself_a_draft_loses_that_word(service, asset_id):
    name = parse_plan(TRIAL).label  # the title with the word for a draft
    service.db.save_plan("trial", name, TRIAL.replace("Trial list", name))
    campaign = service.create(asset_id, "Check", "Tester", stored(service, "trial"))
    assert service.release_plan(campaign, answered(service, campaign)) is True
    assert stored(service, "trial").title == without_draft(name) == "Trial list"


def test_an_ended_campaign_keeps_what_it_is_sealed_with(service, campaign):
    block = answered(service, campaign)
    answered(service, campaign, 1)
    service.close(campaign)
    with pytest.raises(CampaignClosed):
        service.release_plan(campaign, block)
    assert says_draft(service.campaign(campaign)["plan_title"])


# In the window ---------------------------------------------------------------


@pytest.fixture
def page(window, app, asset):
    app.service.db.save_plan("trial", "Trial list", TRIAL)
    campaign = app.service.create(asset, "Check", "Tester", parse_plan(TRIAL))
    window.campaign.refresh()
    window.campaign.show_campaign(campaign)
    return window.campaign, campaign


def test_the_button_shows_only_for_a_draft_that_is_worked_off(page, app):
    shown, campaign = page
    assert shown.plan_list.release_button.isHidden()
    answered(app.service, campaign)
    shown.show_campaign(campaign)
    assert not shown.plan_list.release_button.isHidden()


def test_releasing_asks_first(page, app, monkeypatch):
    shown, campaign = page
    block = answered(app.service, campaign)
    shown.show_campaign(campaign)
    shown.release_plan(block)  # the question is answered with No
    assert says_draft(app.service.plan_blocks(campaign)[0].title)
    monkeypatch.setattr(QMessageBox, "question", lambda *_: QMessageBox.StandardButton.Yes)
    shown.plan_list.release_button.click()
    assert app.service.plan_blocks(campaign)[0].title == "Trial list"
    assert shown.plan_list.release_button.isHidden()
    assert stored(app.service, "trial").released
