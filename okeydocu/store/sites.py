# OkeyDocu - okeydocu/store/sites.py
# Measuring sites of noise measurement and the qualifications that give their absorption area.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A site is kept with its size and open faces; every qualification is kept beside it, the
last one giving the absorption area that counts. Deleting a site takes its qualifications;
the campaigns that measured there keep their own copy."""

from __future__ import annotations

import json
from datetime import datetime


class SitesMixin:
    def sites(self):
        return self.query("SELECT * FROM sites ORDER BY name")

    def site(self, site_id: int):
        return self.one("SELECT * FROM sites WHERE id=?", site_id)

    def save_site(self, name: str, length: float, width: float, height: float,
                  open_faces: tuple[str, ...] = (), note: str = "",
                  site_id: int | None = None) -> int:
        faces = ",".join(open_faces)
        if site_id is None:
            return self.execute(
                "INSERT INTO sites (name, length_m, width_m, height_m, open_faces, note)"
                " VALUES (?, ?, ?, ?, ?, ?)", name, length, width, height, faces, note)
        self.execute("UPDATE sites SET name=?, length_m=?, width_m=?, height_m=?, open_faces=?,"
                     " note=? WHERE id=?", name, length, width, height, faces, note, site_id)
        return site_id

    def delete_site(self, site_id: int) -> None:
        self.execute("DELETE FROM sites WHERE id=?", site_id)

    def add_site_check(self, site_id: int, method: str, absorption_m2: float, state: str = "",
                       tester: str = "", details: dict | None = None,
                       made_at: datetime | None = None) -> int:
        moment = (made_at or datetime.now()).replace(microsecond=0).isoformat()
        return self.execute(
            "INSERT INTO site_checks (site_id, made_at, tester, method, state, absorption_m2,"
            " details_json) VALUES (?, ?, ?, ?, ?, ?, ?)", site_id, moment, tester, method,
            state, absorption_m2, json.dumps(details or {}, ensure_ascii=False))

    def site_checks(self, site_id: int):
        """Newest first."""
        return self.query("SELECT * FROM site_checks WHERE site_id=? ORDER BY made_at DESC, id"
                          " DESC", site_id)

    def last_site_check(self, site_id: int):
        found = self.site_checks(site_id)
        return found[0] if found else None
