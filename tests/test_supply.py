# OkeyDocu - tests/test_supply.py
# Kinds a later version brings reach a database an earlier one made, once.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from importlib import resources

from okeydocu.__main__ import supply
from okeydocu.store import Database
from okeydocu.store.kinds import shipped_kinds
from okeydocu.store.supply import later_kinds, supply_kinds


def older(tmp_path) -> Database:
    """A database as the first release made it: none of the later kinds, none of their lists."""
    db = Database(tmp_path / "okeydocu.sqlite")
    for key in later_kinds():
        db.delete_kind(key)
    db.execute("DELETE FROM choice_lists WHERE key IN ('safety_io_type', 'number_source')")
    return db


def test_a_database_of_the_first_release_gets_the_later_kinds_with_their_lists(tmp_path):
    db = older(tmp_path)
    added = supply_kinds(db, set())
    assert set(added) == later_kinds() and {"emergency_stop", "contactor"} <= set(added)
    assert db.choice_list("safety_io_type") and db.choice_list("number_source")
    stop = db.kind("emergency_stop")
    assert stop.icon == "emergency_stop"
    assert {"safety_function", "number_taken_from", "lot", "input_channel_1"} <= \
        {feature.key for feature in stop.features}
    assert supply_kinds(db, set()) == []


def test_a_kind_offered_once_and_deleted_stays_deleted(tmp_path):
    db = older(tmp_path)
    supply(db, tmp_path)
    db.delete_kind("fan")
    supply(db, tmp_path)
    assert db.kind("fan") is None and db.kind("fuse") is not None
    assert "fan" in (tmp_path / "settings.ini").read_text(encoding="utf-8")


def test_the_kinds_of_the_first_release_are_never_offered_again(tmp_path):
    db = Database(tmp_path / "okeydocu.sqlite")
    db.delete_kind("ladder")
    assert supply_kinds(db, set()) == [] and db.kind("ladder") is None


def test_every_kind_has_its_picture():
    folder = resources.files("okeydocu") / "data" / "icons"
    assert all((folder / f"{kind.icon}.svg").is_file() for kind in shipped_kinds())


def test_a_later_template_is_offered_once(tmp_path):
    db = Database(tmp_path / "okeydocu.sqlite")
    supply(db, tmp_path)
    names = [row["name"] for row in db.templates()]
    assert "Sicherheitsabnahme" in names
    db.execute("DELETE FROM templates WHERE name='Sicherheitsabnahme'")
    supply(db, tmp_path)
    assert "Sicherheitsabnahme" not in [row["name"] for row in db.templates()]
