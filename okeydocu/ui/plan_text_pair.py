# OkeyDocu - okeydocu/ui/plan_text_pair.py
# A text of a plan in the program's language and, beneath it, in a second language.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

"""A text kept once is shown in the program's language and stays in the language it is kept
in while it is left as shown. Once a second language is written, the text is kept per
language, `{de: ..., en: ...}`: each field then shows and writes its own language only, and
an empty one shows what the other languages give as its placeholder. A text of several
paragraphs is kept one paragraph a line, per language as a list of its own."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QLabel, QLineEdit, QPlainTextEdit, QVBoxLayout, QWidget

from ..campaign.plan_language import pick
from ..l10n import available, current, in_language


def kept(stored: str, typed: str) -> str:
    """A shipped text is shown in the current language; left as shown, it stays in the
    language it is kept in, so every other language still finds its translation."""
    return stored if typed == in_language(stored) else typed


def kept_lines(stored: list[str], typed: str) -> list[str]:
    """The same for a text of several paragraphs, one a line: each line left as shown stays
    as it is kept."""
    shown = {in_language(line): line for line in stored}
    lines = [line.strip() for line in typed.splitlines()]
    return [shown.get(line, line) for line in lines if line]


def block(placeholder: str = "") -> QPlainTextEdit:
    """A text of several lines; it shares the height of the form with the other blocks."""
    edit = QPlainTextEdit()
    edit.setProperty("_breeze_force_frame", True)  # a view alone in its layout gets no frame
    edit.setPlaceholderText(placeholder)
    edit.setTabChangesFocus(True)
    edit.setMinimumHeight(3 * edit.fontMetrics().lineSpacing())
    return edit


def written(data: dict | None) -> list[str]:
    """The languages a plan gives texts in besides the program's, in the order met."""
    found: list[str] = []
    for item in [data or {}] + list((data or {}).get("steps") or ()):
        for value in item.values():
            if isinstance(value, dict):
                found += [code for code in value if code != current() and code not in found]
    return found


def _read(edit) -> str:
    return edit.toPlainText() if isinstance(edit, QPlainTextEdit) else edit.text()


def _write(edit, text: str) -> None:
    if isinstance(edit, QPlainTextEdit):
        edit.setPlainText(text)
    else:
        edit.setText(text)


class TextPair(QWidget):
    """Writes nothing itself: `value()` gives what is to be kept for what the fields hold."""

    edited = Signal()

    def __init__(self, several: bool = False, lines: bool = False, placeholder: str = ""):
        super().__init__()
        self.lines = lines  # one paragraph a line, kept as a list
        self.placeholder = placeholder
        self.stored: str | list | dict = ""
        self.code = ""  # the second language, empty with none
        self.filling = False
        self.first = block(placeholder) if several else QLineEdit()
        self.second = block() if several else QLineEdit()
        self.first.setPlaceholderText(placeholder)
        self.second_name = QLabel()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.first, 1)
        layout.addWidget(self.second_name)
        layout.addWidget(self.second, 1)
        for edit in (self.first, self.second):
            changed = edit.textChanged if several else edit.textEdited
            changed.connect(lambda *_: self.filling or self.edited.emit())

    def _text(self, value) -> str:
        if self.lines:
            return "\n".join(value or ())
        return value or ""

    def _typed(self, edit):
        text = _read(edit)
        if self.lines:
            return [line.strip() for line in text.splitlines() if line.strip()]
        return text.strip()

    def show_value(self, value, code: str = "") -> None:
        self.filling = True
        self.stored, self.code = value, code
        if isinstance(value, dict):
            _write(self.first, self._text(value.get(current())))
            _write(self.second, self._text(value.get(code)) if code else "")
            self.first.setPlaceholderText(self._text(pick(value)).replace("\n", " "))
        else:
            shown = [in_language(line) for line in value or ()] if self.lines \
                else in_language(value or "")
            _write(self.first, self._text(shown))
            _write(self.second, "")
            self.first.setPlaceholderText(self.placeholder)
        self.second_name.setText(available().get(code, code))
        self.second_name.setVisible(bool(code))
        self.second.setVisible(bool(code))
        self.filling = False

    def set_placeholder(self, text: str) -> None:
        self.placeholder = text
        if not isinstance(self.stored, dict):
            self.first.setPlaceholderText(text)

    def value(self):
        """Kept once while no second language is written; else per language, the empty ones
        left out. Down to the program's language alone, it is kept once again."""
        first = self._typed(self.first)
        second = self._typed(self.second) if self.code else None
        if not isinstance(self.stored, dict) and not second:
            if self.lines:
                return kept_lines(list(self.stored or ()), _read(self.first))
            return kept(self.stored or "", first)
        given = dict(self.stored) if isinstance(self.stored, dict) else {}
        given[current()] = first
        if self.code:
            given[self.code] = second
        given = {code: text for code, text in given.items() if text}
        if list(given) == [current()]:
            return given[current()]
        return given or ([] if self.lines else "")
