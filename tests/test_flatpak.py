# OkeyDocu - tests/test_flatpak.py
# The files of the Flatpak agree with each other and with the program they pack.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import re
import tomllib
from pathlib import Path

import yaml

from okeydocu.__main__ import desktop_name
from okeydocu.testprojects import PROJECTS

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "packaging" / "flatpak"
DEPS = FOLDER / "python-deps.yaml"
FROM_BASE_APP = {"pyside6"}


def manifest() -> dict:
    (path,) = [found for found in FOLDER.glob("*.yaml") if found != DEPS]
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert path.stem == loaded["id"]
    return loaded


def beside(suffix: str) -> str:
    return (FOLDER / f"{manifest()['id']}{suffix}").read_text(encoding="utf-8")


def plain(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def carried() -> dict[str, str]:
    """Name and version of every wheel the Flatpak brings."""
    sources = yaml.safe_load(DEPS.read_text(encoding="utf-8"))["sources"]
    wheels = (source["url"].rsplit("/", 1)[1].split("-") for source in sources)
    return {plain(parts[0]): parts[1] for parts in wheels}


def test_inside_a_flatpak_the_windows_belong_to_its_desktop_entry(monkeypatch):
    monkeypatch.delenv("FLATPAK_ID", raising=False)
    assert desktop_name() == "okeydocu"
    monkeypatch.setenv("FLATPAK_ID", "org.example.Program")
    assert desktop_name() == "org.example.Program"


def test_manifest_launcher_and_description_carry_one_id():
    app_id = manifest()["id"]
    assert f"Icon={app_id}\n" in beside(".desktop")
    description = beside(".metainfo.xml")
    assert f"<id>{app_id}</id>" in description
    assert f">{app_id}.desktop</launchable>" in description


def test_the_launcher_starts_the_command_of_the_manifest():
    command = manifest()["command"]
    started = re.findall(r"^Exec=(\S+)", beside(".desktop"), re.MULTILINE)
    assert started and set(started) == {command}


def test_every_action_of_the_launcher_opens_a_test_project_the_program_has():
    asked = re.findall(r"^Exec=\S+ --testproject (\S+)$", beside(".desktop"), re.MULTILINE)
    assert asked
    assert set(asked) <= set(PROJECTS)


def test_the_flatpak_carries_what_the_program_asks_for_in_the_pinned_versions():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    asked = {plain(re.match(r"[A-Za-z0-9_.-]+", line).group()) for line in project["dependencies"]}
    wheels = carried()
    assert asked - FROM_BASE_APP <= set(wheels)
    lines = (ROOT / "requirements.txt").read_text(encoding="utf-8").split()
    pins = dict(line.split("==") for line in lines)
    for name, version in pins.items():
        if plain(name) in wheels:
            assert wheels[plain(name)] == version, name
