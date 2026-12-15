# OkeyDocu - tests/test_restore.py
# The restore: a backup put in the place of the data, the data that were there set aside.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import json
import os
import sqlite3
import zipfile
from pathlib import Path

import pytest

from okeydocu import backup_command, restore
from okeydocu.__main__ import options
from okeydocu.backup import write_backup
from okeydocu.restore import RestoreError, restore_backup
from okeydocu.running import LOCK, DataInUse, alone, working

from .test_backup import data  # noqa: F401  (the fixture with a campaign and its files)


@pytest.fixture
def backup(data, tmp_path):  # noqa: F811
    return write_backup(data["root"], tmp_path / "backup.zip").path


@pytest.fixture
def present(tmp_path):
    """A data folder that holds data of its own, and things a backup never holds."""
    root = tmp_path / "present"
    (root / "campaigns" / "old" / "photos").mkdir(parents=True)
    (root / "campaigns" / "old" / "photos" / "old.jpg").write_bytes(b"old photo")
    (root / "okeydocu.sqlite").write_bytes(b"old database")
    (root / "okeydocu.sqlite-wal").write_bytes(b"old journal")
    (root / "settings.ini").write_text("[old]\n", encoding="utf-8")
    (root / "climate-sensors.json").write_text("[]", encoding="utf-8")
    (root / "okeydocu.sqlite.before-something").write_bytes(b"kept")
    (root / "testprojects").mkdir()
    (root / "testprojects" / "note.txt").write_text("kept", encoding="utf-8")
    return root


def tree(root: Path) -> dict[str, bytes]:
    return {path.relative_to(root).as_posix(): path.read_bytes()
            for path in sorted(root.rglob("*")) if path.is_file() and path.name != LOCK}


def altered(source: Path, target: Path, manifest=None, extra=None, drop=()) -> Path:
    """The backup again, with other words in the manifest, more entries or fewer."""
    with zipfile.ZipFile(source) as old, zipfile.ZipFile(target, "w") as new:
        for info in old.infolist():
            body = old.read(info)
            if info.filename == "manifest.json" and manifest:
                body = json.dumps({**json.loads(body), **manifest}).encode()
            if info.filename not in drop:
                new.writestr(info.filename, body)
        for name, body in (extra or {}).items():
            new.writestr(name, body)
    return target


def test_a_backup_restored_into_an_empty_folder_is_the_data_again(backup, tmp_path):
    root = tmp_path / "empty"
    restored = restore_backup(backup, root)
    with zipfile.ZipFile(backup) as archive:
        held = {name: archive.read(name) for name in archive.namelist()
                if name != "manifest.json"}
    assert tree(root) == held
    assert restored.files == len(held) and restored.aside is None and restored.missing == ()
    database = sqlite3.connect(root / "okeydocu.sqlite")
    assert database.execute("SELECT title, status FROM campaigns").fetchall() == [
        ("Check", "closed")]
    database.close()


def test_the_data_that_were_there_are_set_aside_and_nothing_is_deleted(backup, present):
    before = tree(present)
    restored = restore_backup(backup, present)
    assert restored.aside.parent == present and restored.aside.name.startswith("before-restore-")
    kept = {"okeydocu.sqlite.before-something", "testprojects/note.txt"}
    assert tree(restored.aside) == {name: body for name, body in before.items()
                                    if name not in kept}
    assert "okeydocu.sqlite-wal" in tree(restored.aside)  # never applied to the database restored
    now = tree(present)
    assert kept <= set(now) and now.get("settings.ini") != b"[old]\n"
    assert "okeydocu.sqlite-wal" not in now
    assert not [name for name in now if name.startswith("campaigns/old/")]
    assert not list(present.glob("*.part"))


def test_a_file_keeps_the_time_it_had_in_the_backup(data, backup, tmp_path):  # noqa: F811
    root = tmp_path / "empty"
    restore_backup(backup, root)
    name = f"campaigns/{data['uuid']}/attachments"
    for path in (data["root"] / name).iterdir():
        assert abs((root / name / path.name).stat().st_mtime - path.stat().st_mtime) <= 2


def test_progress_counts_the_files(backup, tmp_path):
    steps = []
    restored = restore_backup(backup, tmp_path / "empty", lambda *step: steps.append(step))
    assert steps == [(count, restored.files) for count in range(1, restored.files + 1)]


# What is refused leaves the data folder as it was -------------------------------


def refused(source: Path, root: Path) -> None:
    before = tree(root)
    with pytest.raises(RestoreError):
        restore_backup(source, root)
    assert tree(root) == before
    assert not list(root.glob("*.part")) and not list(root.glob("before-restore-*"))


def test_a_file_that_is_no_backup_is_refused(backup, present, tmp_path):
    other = tmp_path / "other.zip"
    with zipfile.ZipFile(other, "w") as archive:
        archive.writestr("okeydocu.sqlite", b"x")
    refused(other, present)
    (tmp_path / "text.zip").write_text("no archive", encoding="utf-8")
    refused(tmp_path / "text.zip", present)
    refused(altered(backup, tmp_path / "format.zip", manifest={"format": 99}), present)
    refused(altered(backup, tmp_path / "bare.zip", drop=("okeydocu.sqlite",)), present)
    with pytest.raises(OSError):
        restore_backup(tmp_path / "absent.zip", present)


def test_a_backup_of_another_version_of_the_database_is_refused(backup, present, tmp_path):
    refused(altered(backup, tmp_path / "old.zip", manifest={"schema": 1}), present)


@pytest.mark.parametrize("name", ["../outside.txt", "campaigns/../../outside.txt",
                                  "/tmp/outside.txt", "elsewhere/file.txt", "program.py"])
def test_an_entry_that_leaves_the_data_folder_is_refused(backup, present, tmp_path, name):
    refused(altered(backup, tmp_path / "wide.zip", extra={name: b"x"}), present)
    assert not (tmp_path / "outside.txt").exists()


def test_a_damaged_entry_is_refused(backup, present, tmp_path):
    damaged = tmp_path / "damaged.zip"
    content = backup.read_bytes()
    assert content.count(b"%PDF-1.4 test") == 1
    damaged.write_bytes(content.replace(b"%PDF-1.4 test", b"%PDF-1.4 tesT"))
    refused(damaged, present)


def test_a_move_that_fails_is_taken_back(backup, present, monkeypatch):
    moves = []

    def failing(origin, target):
        moves.append(origin)
        if len(moves) == 7:  # five entries are aside, one of the backup is in
            raise OSError("no room")
        os.rename(origin, target)

    before = tree(present)
    monkeypatch.setattr(restore.os, "replace", failing)
    with pytest.raises(OSError, match="no room"):
        restore_backup(backup, present)
    assert tree(present) == before and not list(present.glob("before-restore-*"))


# The program and a restore never share a data folder -----------------------------


def test_a_restore_is_refused_while_the_program_runs(backup, present):
    first = working(present)
    second = working(present)  # two windows share the folder
    before = tree(present)
    with pytest.raises(DataInUse):
        restore_backup(backup, present)
    assert tree(present) == before
    first.close()
    second.close()
    assert restore_backup(backup, present).aside is not None


def test_the_program_is_refused_while_a_restore_runs(present):
    with alone(present), pytest.raises(DataInUse):
        working(present)
    working(present).close()


# From the command line ---------------------------------------------------------


def test_the_option_takes_the_file_and_excludes_a_backup():
    assert options([]).restore is None
    assert options(["--restore", "/tmp/x.zip"]).restore == "/tmp/x.zip"
    with pytest.raises(SystemExit):
        options(["--backup", "--restore", "/tmp/x.zip"])


def test_the_command_prints_where_the_present_data_went(backup, present, monkeypatch, capsys):
    monkeypatch.setenv("OKEYDOCU_DATA", str(present))
    assert backup_command.run_restore(str(backup)) == backup_command.DONE
    said = capsys.readouterr()
    aside = next(present.glob("before-restore-*"))
    assert said.out == f"{aside}\n" and "files in" in said.err


def test_the_command_prints_nothing_where_no_data_were(backup, tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("OKEYDOCU_DATA", str(tmp_path / "empty"))
    assert backup_command.run_restore(str(backup)) == backup_command.DONE
    assert capsys.readouterr().out == ""
    assert (tmp_path / "empty" / "okeydocu.sqlite").is_file()


def test_the_command_says_what_the_backup_lacked(backup, tmp_path, monkeypatch, capsys):
    lacking = altered(backup, tmp_path / "lacking.zip", manifest={"missing": ["a/b.jpg"]})
    monkeypatch.setenv("OKEYDOCU_DATA", str(tmp_path / "empty"))
    assert backup_command.run_restore(str(lacking)) == backup_command.INCOMPLETE
    assert "the backup lacks a/b.jpg" in capsys.readouterr().err


def test_the_command_that_fails_changes_nothing_and_ends_with_one(present, tmp_path, monkeypatch,
                                                                  capsys):
    monkeypatch.setenv("OKEYDOCU_DATA", str(present))
    before = tree(present)
    assert backup_command.run_restore(str(tmp_path / "absent.zip")) == backup_command.FAILED
    said = capsys.readouterr()
    assert said.out == "" and "restore failed" in said.err and tree(present) == before
