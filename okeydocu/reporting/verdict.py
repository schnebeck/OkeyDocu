# OkeyDocu - okeydocu/reporting/verdict.py
# The overall verdict of a report: passed only where everything judged passed and nothing is open.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from ..campaign.areas import ELECTRICAL, area_of
from ..l10n import tr
from ..model import Verdict


def overall_verdict(steps: list) -> str:
    """Summarise honestly: a step still open or left empty is not a pass. A step skipped
    with its reason leaves the result as it is; without anything judged there is no pass.
    Noise readings are figures, not passes: they stay out, and a campaign of noise alone says
    that its emission was determined."""
    judged = [step for step in steps if area_of(step.function) == ELECTRICAL]
    if not judged and steps:
        return tr("Noise emission determined")
    steps = judged
    verdicts = [m.data.verdict for step in steps for m in step.measurements]
    if Verdict.FAILED in verdicts:
        return tr("Failed")
    complete = bool(verdicts) and all(
        s.left_out or (s.status == "done" and s.measurements) for s in steps
    )
    if complete and all(v is Verdict.PASSED for v in verdicts):
        return tr("Passed")
    return tr("Not completely tested")
