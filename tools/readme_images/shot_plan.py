# OkeyDocu - tools/readme_images/shot_plan.py
# A picture of a test plan run, its measuring step ready to be measured through the guide.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Writes plan-guide: the electrical test of a machine run as a plan with the instrument
connected, its first step offering the guided measurement; and plan-window, the measuring
window that step opens, to be laid over it."""

from okeydocu.devices.guide import CONNECT

import demo
from staging import LANG, breeze, connected_prime, go_live, save

PLAN = "machine_initial_test"


def test_plan(window, app, qtbot, monkeypatch):
    breeze()
    connected_prime(monkeypatch)
    ids = demo.plant(app, LANG)
    campaign = demo.open_campaign(app, ids, demo.WORDS[LANG]["now"], LANG)
    plan = next(found for found in window.guided.plans if found.key == PLAN)
    key = app.service.assign_plan(campaign, plan)
    window.resize(1560, 900)
    window.campaign.refresh()
    page = window.campaign
    go_live(page, campaign, qtbot)
    page.run_plan(next(block for block in app.service.plan_blocks(campaign) if block.key == key))
    qtbot.wait(500)
    assert page.guided.guide_button.isVisible()
    save(window, f"plan-guide-{LANG}")
    page.guided.guide_button.click()
    measuring = page.guide_window
    measuring.resize(1440, 960)
    measuring.show_place(ids["machine"])
    measuring.go_to(CONNECT)
    qtbot.wait(3000)
    save(measuring, f"plan-window-{LANG}")
    page.close_guide()
