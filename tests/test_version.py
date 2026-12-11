# OkeyDocu - tests/test_version.py
# The version is named once, by the program; the package and the Flatpak follow it.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

import re
import tomllib
from pathlib import Path
from xml.etree import ElementTree

from okeydocu import __version__

ROOT = Path(__file__).resolve().parent.parent
METAINFO = ROOT / "packaging" / "flatpak" / "io.github.schnebeck.OkeyDocu.metainfo.xml"


def test_the_version_has_three_numbers():
    assert re.fullmatch(r"\d+\.\d+\.\d+", __version__)


def test_the_package_takes_its_version_from_the_program():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert "version" not in project["project"]
    assert project["project"]["dynamic"] == ["version"]
    assert project["tool"]["setuptools"]["dynamic"]["version"] == {
        "attr": "okeydocu.__version__"}


def test_the_newest_release_of_the_flatpak_is_the_version_of_the_program():
    releases = ElementTree.parse(METAINFO).getroot().findall("./releases/release")
    assert releases[0].get("version") == __version__
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", releases[0].get("date"))
