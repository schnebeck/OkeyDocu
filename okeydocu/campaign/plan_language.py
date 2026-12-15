# OkeyDocu - okeydocu/campaign/plan_language.py
# The words of plans and instructions as read from YAML, told in the current language.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Shipped plans and instructions are written in English and translated by the catalogues;
plans a user wrote are in the user's language and stay as they are unless a catalogue knows
them. Keys, functions, sockets and terminal ids are never translated.

A text of a step may also be given per language, `{en: ..., de: ...}`; a list of paragraphs
then as `{en: [...], de: [...]}`. Such texts are gathered under `languages`, which a stored
step keeps, so every language a protocol is written in finds its own words. Under `plan` the
same holds the name of the plan the step came with."""

from __future__ import annotations

from typing import Callable, Iterator

from ..l10n import SOURCE, current, in_language

TEXT_FIELDS = ("title", "selector", "source", "text", "dut", "question")
LIST_FIELDS = ("instructions", "warnings")
LANGUAGES = "languages"
PLAN = "plan"  # under `languages`: the name of the step's plan


def pick(given):
    """Of a text given per language the current one; else the source language, else the
    first one given. A text given once is returned as it is."""
    if not isinstance(given, dict):
        return given
    for code in (current(), SOURCE):
        if given.get(code):
            return given[code]
    return next((text for text in given.values() if text), "")


def variants(raw: dict) -> dict:
    """The texts of `raw` given per language, by field, as a stored step keeps them."""
    found = dict(raw.get(LANGUAGES) or {})
    for name in TEXT_FIELDS + LIST_FIELDS:
        if isinstance(raw.get(name), dict):
            found[name] = raw[name]
    return found


def plan_name(languages: dict, stored: str) -> str:
    """The name of a step's plan in the current language."""
    given = (languages or {}).get(PLAN)
    return in_language(pick(given) if given else stored)


def _setting(item, change: Callable[[str], str]):
    """A setting as a plan file writes it, `{name: value}`, or as a stored step keeps it,
    `[name, value]`."""
    if isinstance(item, dict):
        return {change(str(key)): change(str(value)) for key, value in item.items()}
    key, value = item
    return [change(str(key)), change(str(value))]


def _changed(raw: dict, change: Callable[[str], str]) -> dict:
    data = dict(raw)
    for name in TEXT_FIELDS:
        if isinstance(data.get(name), str):
            data[name] = change(data[name])
    for name in LIST_FIELDS:
        if name in data and not isinstance(data[name], dict):  # per language: picked first
            data[name] = [change(str(item)) for item in data[name] or ()]
    if "settings" in data:
        data["settings"] = [_setting(item, change) for item in data["settings"] or ()]
    wiring = data.get("wiring")
    if wiring:
        data["wiring"] = {
            **wiring,
            "object_label": change(wiring.get("object_label", "")),
            "terminals": [{**terminal, "label": change(terminal["label"])}
                          for terminal in wiring.get("terminals", ())],
        }
    return data


def told(raw: dict) -> dict:
    """A step, instruction or plan head with its words in the current language. Texts given
    per language stay gathered under `languages`."""
    given = variants(raw)
    if not given:
        return _changed(raw, in_language)
    data = {**raw, **{name: pick(texts) for name, texts in given.items() if name != PLAN}}
    data[LANGUAGES] = given
    return _changed(data, in_language)


def words(raw: dict) -> Iterator[str]:
    """Every text of a step, instruction or plan head that a catalogue may translate."""
    found: list[str] = []

    def collect(text: str) -> str:
        if text:
            found.append(text)
        return text

    _changed(raw, collect)
    return iter(found)
