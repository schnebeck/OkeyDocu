# OkeyDocu - okeydocu/ui/side_panel.py
# The panels beside the measurements: all can be seen at once, each can be folded.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Opus 5.5
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from PySide6.QtCore import QEvent, QSize, Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QSizePolicy,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from .framed import TEXT, Framed

SECTION_ALERT = "#d35400"


class Section(Framed):
    """Heading and content, a row of the table the sections form: the panel lets the first
    one on show begin the frame, each closes it below for the next."""

    folded = Signal()

    def __init__(self, title: str, content: QWidget, grows: bool = True):
        super().__init__(top=False, joined=True)
        self.title = title
        self.grows = grows  # takes a share of free height while it is open
        self.content = content
        self.toggle = QToolButton()
        self.toggle.setCheckable(True)
        self.toggle.setChecked(True)
        self.toggle.setAutoRaise(True)
        self.toggle.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.toggle.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.toggle.setStyleSheet("QToolButton { font-weight: bold; text-align: left; }")
        self.toggle.toggled.connect(self._toggled)
        self.body = QWidget()
        self.empty = False
        self.placeholder = QLabel()  # stands for content that has nothing to show
        self.placeholder.setWordWrap(True)
        self.placeholder.setEnabled(False)
        self.placeholder.hide()
        inset = QVBoxLayout(self.body)
        inset.setContentsMargins(TEXT, 0, TEXT, 0)
        inset.addWidget(content)
        inset.addWidget(self.placeholder)
        self.head = QHBoxLayout()
        self.head.setSpacing(0)
        self.head.addWidget(self.toggle, 1)
        self.box.addLayout(self.head)
        self.box.addWidget(self.body, 1)
        self.set_count(None)
        self._show_arrow()

    def add_action(self, button: QWidget) -> None:
        """What is done with the whole content stands at the end of the heading."""
        self.head.addWidget(button)

    def set_empty(self, text: str | None) -> None:
        """With nothing to show, a short line instead of the content, and no share of room."""
        self.empty = text is not None
        self.placeholder.setText(text or "")
        self.placeholder.setVisible(self.empty)
        self.content.setVisible(not self.empty)
        self.folded.emit()

    def set_quiet(self, quiet: bool) -> None:
        """Keeps its content in view but takes no share of the free room."""
        self.empty = quiet
        self.folded.emit()

    def set_count(self, count: int | None) -> None:
        self.toggle.setText(self.title if count is None else f"{self.title} ({count})")

    def set_alert(self, on: bool) -> None:
        """A heading in the warning colour for something still to be done here."""
        colour = f" color: {SECTION_ALERT};" if on else ""
        self.toggle.setStyleSheet(
            f"QToolButton {{ font-weight: bold; text-align: left;{colour} }}")

    @property
    def expanded(self) -> bool:
        return self.toggle.isChecked()

    def _show_arrow(self) -> None:
        self.toggle.setArrowType(
            Qt.ArrowType.DownArrow if self.expanded else Qt.ArrowType.RightArrow
        )

    def event(self, event) -> bool:
        # Shown or hidden by the page, another section may be the first: the panel looks.
        if event.type() in (QEvent.Type.ShowToParent, QEvent.Type.HideToParent):
            self.folded.emit()
        return super().event(event)

    def _toggled(self, expanded: bool) -> None:
        self.body.setVisible(expanded)
        self._show_arrow()
        self.folded.emit()  # the panel shares the room out again


class SidePanel(QScrollArea):
    """Sections stand on each other as the rows of one table and share the height. When they need more than there is, the panel scrolls
    instead of pressing a section below the size its fields need."""

    def __init__(self):
        super().__init__()
        self.sections: list[Section] = []
        self.widest = 0  # the most its content has asked for
        inner = QWidget()
        self.column = QVBoxLayout(inner)
        self.column.setContentsMargins(0, 0, 0, 0)
        self.column.setSpacing(0)
        self.column.addStretch(0)  # takes the room once everything is folded
        self.setWidget(inner)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

    def eventFilter(self, watched, event) -> bool:
        # A scroll area keeps a change of what its content needs to itself. Whoever lays
        # the panel out has to hear of it, or content grown wider is cut at the edge.
        if watched is self.widget() and event.type() == QEvent.Type.LayoutRequest:
            self.updateGeometry()
        return super().eventFilter(watched, event)

    def minimumSizeHint(self) -> QSize:
        """As narrow as the sections allow, but free in height: that is what scrolls. The
        width never falls back: a panel that followed every name it shows would twitch."""
        needed = self.widget().minimumSizeHint().width()
        self.widest = max(self.widest, needed + self.verticalScrollBar().sizeHint().width())
        return QSize(self.widest, 0)

    def add(self, title: str, content: QWidget, grows: bool = True) -> Section:
        section = Section(title, content, grows)
        section.folded.connect(self._share_room)
        self.column.insertWidget(len(self.sections), section)
        self.sections.append(section)
        self._share_room()
        return section

    def _share_room(self) -> None:
        """Only open sections with something to show grow; the others keep to their content.

        Free room goes by stretch: to the growing sections, or to the space at the end while
        none grows. A section is never capped at its size hint, which assumes a wider column
        and so fewer lines of wrapped text than the panel shows; its height follows its width.
        """
        growing = False
        first = next((section for section in self.sections if not section.isHidden()), None)
        for index, section in enumerate(self.sections):
            section.set_top(section is first)
            grows = section.grows and section.expanded and not section.empty
            growing = growing or grows
            self.column.setStretch(index, 1 if grows else 0)
            policy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
            policy.setHeightForWidth(True)
            section.setSizePolicy(policy)
        self.column.setStretch(len(self.sections), 0 if growing else 1)
