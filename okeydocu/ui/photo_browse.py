# OkeyDocu - okeydocu/ui/photo_browse.py
# The photos of a campaign looked at large, one after the other in the order they were taken.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime

from PySide6.QtWidgets import QWidget

from ..l10n import moment, tr
from .common import AppContext
from .photo_paging import Paging
from .photo_preview import PhotoPreview

Words = Callable[[int], str | None]  # what a caller knows to say about a photo, by its id


def in_order(app: AppContext, photo_id: int) -> list:
    """The photos of the campaign this one belongs to, as they were taken; those without a
    time come last. A photo whose file is gone is left out, but never the one asked for."""
    own = app.db.one("SELECT campaign_id FROM photos WHERE id=?", photo_id)
    if own is None:
        return []
    service, campaign = app.service, own["campaign_id"]
    rows = [row for row in service.photos(campaign)
            if row["id"] == photo_id or service.photo_path(campaign, row["file_name"]).is_file()]
    return sorted(rows, key=lambda row: (row["taken_at"] is None, row["taken_at"] or "", row["id"]))


def taken_words(row) -> str:
    taken = row["taken_at"]
    when = moment(datetime.fromisoformat(taken), seconds=True) if taken else tr("without time taken")
    return tr("Taken {taken}", taken=when)


def browse(parent: QWidget, app: AppContext, photo_id: int, words: Words | None = None) -> None:
    """Shows the photo large. Its arrows lead to the photo taken before and after it, card
    after card, until one is left without an arrow."""
    wanted: int | None = photo_id
    while wanted is not None:
        rows = in_order(app, wanted)
        ids = [row["id"] for row in rows]
        if wanted not in ids:
            return
        at = ids.index(wanted)
        row = rows[at]
        paging = Paging(ids[at - 1] if at else None, ids[at + 1] if at + 1 < len(ids) else None,
                        at + 1, len(ids))
        caption = (words(wanted) if words else None) or taken_words(row)
        path = app.service.photo_path(row["campaign_id"], row["file_name"])
        card = PhotoPreview(row["original_name"], caption, path, parent, app, wanted, paging)
        card.exec()
        wanted = card.wanted
