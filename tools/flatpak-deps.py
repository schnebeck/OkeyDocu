#!/usr/bin/env python3
# OkeyDocu - tools/flatpak-deps.py
# Writes packaging/flatpak/python-deps.yaml: the Python packages the Flatpak carries beside
# PySide6, each as a wheel with its address and checksum, so the build needs no network.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later
"""The packages are those pyproject.toml asks for, in the versions requirements.txt pins. pip
resolves them, with all they pull in, for the Python of the runtime; nothing is installed."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "packaging" / "flatpak" / "python-deps.yaml"
PYTHON = "3.13"  # the Python of the runtime the manifest names
ABIS = ("cp313", "abi3", "none")
PLATFORMS = ("manylinux_2_28_x86_64", "manylinux_2_17_x86_64", "manylinux2014_x86_64", "any")
FROM_BASE_APP = {"pyside6"}
RESOLVE_TIMEOUT_S = 600

HEAD = f"""\
# OkeyDocu - packaging/flatpak/python-deps.yaml
# The Python packages beside PySide6, as wheels for Python {PYTHON} on x86_64.
# Written by tools/flatpak-deps.py from pyproject.toml and requirements.txt; not edited by hand.
#
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

name: python-deps
buildsystem: simple
build-commands:
  - pip3 install --no-index --no-deps --prefix=${{FLATPAK_DEST}} *.whl
sources:
"""


def plain(name: str) -> str:
    """A package name as PyPI compares it."""
    return re.sub(r"[-_.]+", "-", name).lower()


def wanted() -> list[str]:
    """The pinned lines of requirements.txt for what the program needs at run time."""
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    names = {plain(re.match(r"[A-Za-z0-9_.-]+", line).group()) for line in project["dependencies"]}
    names -= FROM_BASE_APP
    lines = (ROOT / "requirements.txt").read_text(encoding="utf-8").split()
    pins = [line for line in lines if plain(line.partition("==")[0]) in names]
    missing = names - {plain(line.partition("==")[0]) for line in pins}
    if missing:
        raise SystemExit(f"not pinned in requirements.txt: {', '.join(sorted(missing))}")
    return pins


def resolve(pins: list[str]) -> list[dict]:
    """What pip would install for these pins on the runtime's Python, wheels only."""
    with tempfile.TemporaryDirectory() as folder:
        report = Path(folder) / "report.json"
        command = [sys.executable, "-m", "pip", "install", "--quiet", "--dry-run",
                   "--ignore-installed", "--only-binary=:all:", "--implementation", "cp",
                   "--python-version", PYTHON, "--target", str(Path(folder) / "none"),
                   "--report", str(report)]
        for abi in ABIS:
            command += ["--abi", abi]
        for platform in PLATFORMS:
            command += ["--platform", platform]
        subprocess.run(command + pins, check=True, timeout=RESOLVE_TIMEOUT_S)
        return json.loads(report.read_text(encoding="utf-8"))["install"]


def source(item: dict) -> str:
    """One wheel as a source of the module."""
    info = item["download_info"]
    checksum = info["archive_info"]["hashes"]["sha256"]
    return f"  - type: file\n    url: {info['url']}\n    sha256: {checksum}\n"


def main() -> int:
    found = sorted(resolve(wanted()), key=lambda item: plain(item["metadata"]["name"]))
    TARGET.write_text(HEAD + "".join(source(item) for item in found), encoding="utf-8")
    print(f"{TARGET.relative_to(ROOT)}: {len(found)} packages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
