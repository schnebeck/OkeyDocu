# OkeyDocu - okeydocu/ui/photo_paging.py
# Leaving the large photo view: to the photo taken before or after it, or for good.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from dataclasses import astuple, dataclass

from PySide6.QtCore import QEvent, QSize, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QHBoxLayout, QSizePolicy, QStyle, QToolButton, QWidget

from ..l10n import tr

ARROW_PX = 40
ARROW_ICON_PX = 28
PAGING_PX = 2 * ARROW_PX + 12  # both arrows and the room between them and the picture
PAGE_KEYS = {
    Qt.Key.Key_Left: "before_button",
    Qt.Key.Key_PageUp: "before_button",
    Qt.Key.Key_Right: "after_button",
    Qt.Key.Key_PageDown: "after_button",
}
CURSOR_KEYS = (Qt.Key.Key_Left, Qt.Key.Key_Right)
OWN_MODIFIERS = (Qt.KeyboardModifier.NoModifier, Qt.KeyboardModifier.KeypadModifier)


@dataclass(frozen=True)
class Paging:
    """Where a photo stands among those of its campaign, in the order they were taken."""

    before: int | None  # the photo taken before it, if there is one
    after: int | None
    number: int
    count: int


class PhotoPaging:
    """Needs `head`, `hint`, `editable`, `role()`, `marks()` and `view` of the photo card.

    An arrow leaves the card for another photo: `wanted` names it, and what was changed on
    this one is kept, as "Apply" keeps it. The cross leaves like Esc does. Left, Right, Page Up
    and Page Down press the arrows."""

    wanted: int | None = None

    def _beside(self, canvas: QWidget, paging: Paging | None) -> QHBoxLayout:
        """The picture between its two arrows; without paging the picture alone."""
        row = QHBoxLayout()
        row.setSpacing(6)
        self.close_button = self._flat("window-close", QStyle.StandardPixmap.SP_TitleBarCloseButton,
                                       tr("Close (Esc)"))
        self.close_button.clicked.connect(lambda _=False: self.reject())
        self.head.addWidget(self.close_button, 0, Qt.AlignmentFlag.AlignTop)
        if paging is None:
            row.addWidget(canvas, 1)
            return row
        self.before_button = self._arrow("go-previous", QStyle.StandardPixmap.SP_ArrowLeft,
                                         tr("Photo taken before (Left, Page Up)"), paging.before)
        self.after_button = self._arrow("go-next", QStyle.StandardPixmap.SP_ArrowRight,
                                        tr("Photo taken after (Right, Page Down)"), paging.after)
        row.addWidget(self.before_button)
        row.addWidget(canvas, 1)
        row.addWidget(self.after_button)
        self.place_words = tr("Photo {number} of {count}", number=paging.number,
                              count=paging.count)
        return row

    def _flat(self, icon: str, fallback: QStyle.StandardPixmap, tip: str) -> QToolButton:
        button = QToolButton()
        button.setIcon(QIcon.fromTheme(icon, button.style().standardIcon(fallback)))
        button.setAutoRaise(True)
        button.setToolTip(tip)
        button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        return button

    def _arrow(self, icon: str, fallback: QStyle.StandardPixmap, tip: str,
               photo_id: int | None) -> QToolButton:
        """As high as the picture, so it is hit without aiming; grey where no photo follows."""
        button = self._flat(icon, fallback, tip)
        button.setFixedWidth(ARROW_PX)
        button.setIconSize(QSize(ARROW_ICON_PX, ARROW_ICON_PX))
        button.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        button.setEnabled(photo_id is not None)
        button.clicked.connect(lambda _=False: self._page(photo_id))
        return button

    def _state(self) -> tuple:
        return self.role(), [astuple(mark) for mark in self.marks()], self.view

    def _remember(self) -> None:
        """What the photo looked like when it came up: an arrow saves only what differs."""
        self._loaded = self._state() if self.editable else None

    def _page(self, photo_id: int | None) -> None:
        if photo_id is None:
            return
        self.wanted = photo_id
        if self.editable and self._state() != self._loaded:
            self.accept()
        else:
            self.reject()

    def event(self, event) -> bool:
        """Left and Right page unless a text moves its cursor with them. A key no text claims
        is offered to the card before it is pressed; the card then takes the focus, so the
        press arrives here instead of moving the focus from button to button."""
        if event.type() == QEvent.Type.ShortcutOverride and self._pages_by_cursor(event):
            self.setFocus()
        return super().event(event)

    def _pages_by_cursor(self, event) -> bool:
        if event.key() not in CURSOR_KEYS or event.modifiers() not in OWN_MODIFIERS:
            return False
        return hasattr(self, "before_button")

    def keyPressEvent(self, event) -> None:
        button = getattr(self, PAGE_KEYS.get(event.key(), ""), None)
        if button is not None:
            button.click()
        else:
            super().keyPressEvent(event)
