# awpcopilot/gui/widgets/step_bar.py
from __future__ import annotations
from typing import List, Optional

from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QFont, QFontMetrics
from PySide6.QtWidgets import (
    QWidget,
    QScrollArea,
    QHBoxLayout,
    QPushButton,
    QSizePolicy,
    QFrame,
)

from awpcopilot.gui.theme import input_bg_color, icon_color

# horizontal bar with selectable steps represented as buttons
class StepBar(QWidget):
    # signal emitted when a step is selected
    step_selected = Signal(object)

    _BTN_H = 25

    def __init__(self, step_names: List[str], parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self._active_btn: Optional[QPushButton] = None
        self._by_name: dict[str, QPushButton] = {}

        # compute minimum width based on longest label
        font = QFont("Arial", 10)
        fm   = QFontMetrics(font)
        self._btn_min_w = max(fm.horizontalAdvance(s) for s in step_names) + 16

        # scroll area to contain buttons if they overflow
        self._scroll = QScrollArea()
        self._scroll.setFrameShape(QFrame.NoFrame)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._scroll.setFixedHeight(self._BTN_H + 4)
        self._scroll.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        # container for buttons
        container = QWidget()
        lay = QHBoxLayout(container)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)

        # create step buttons
        self._buttons: list[QPushButton] = []
        for name in step_names:
            btn = QPushButton(name)
            btn.setFont(font)
            btn.setCheckable(True)
            btn.setMinimumWidth(self._btn_min_w)
            btn.setFixedHeight(self._BTN_H)
            btn.setStyleSheet(self._style())
            btn.clicked.connect(lambda checked, b=btn: self._click(b, checked))
            lay.addWidget(btn)
            self._buttons.append(btn)
            self._by_name[name] = btn

        self._scroll.setWidget(container)

        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(self._scroll)

        # update scroll mode after layout pass
        QTimer.singleShot(0, self._update_scroll_mode)
        
        # select first step initially
        if self._buttons:
            first = self._buttons[0]
            first.setChecked(True)
            self._active_btn = first
            QTimer.singleShot(0, lambda: self.step_selected.emit(first.text()))

    # return name of currently selected step
    def current_step(self) -> str | None:
        return self._active_btn.text() if self._active_btn else None

    # enable all step buttons
    def enable(self):
        for b in self._buttons:
            b.setEnabled(True)

    # disable all step buttons
    def disable(self):
        for b in self._buttons:
            b.setDisabled(True)

    # handle click on a step button
    def _click(self, btn: QPushButton, checked: bool):
        if btn is self._active_btn:
            btn.setChecked(True)
            return

        if checked:
            if self._active_btn:
                self._active_btn.setChecked(False)
            self._active_btn = btn
            self.step_selected.emit(btn.text())

    # update scroll behavior on resize
    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._update_scroll_mode()

    # ensure scroll area resizes only if all buttons fit
    def _update_scroll_mode(self):
        avail   = self._scroll.viewport().width()
        spacing = self._scroll.widget().layout().spacing()
        need    = len(self._buttons) * self._btn_min_w + (len(self._buttons) - 1) * spacing
        self._scroll.setWidgetResizable(avail >= need)
        
    # enable or disable a specific step button by name
    def set_enabled(self, name: str, enabled: bool) -> None:
        b = self._by_name.get(name)
        if b:
            b.setEnabled(enabled)

    # check if a specific step button is enabled
    def is_enabled(self, name: str) -> bool:
        b = self._by_name.get(name)
        return b.isEnabled() if b else False

    # programmatically select a step by name
    def select_step(self, name: str) -> None:
        b = self._by_name.get(name)
        if b and b.isEnabled():
            b.click()

    # stylesheet for step buttons
    @staticmethod
    def _style() -> str:
        return f"""
        QPushButton {{
            background-color: {input_bg_color()};
            color: white;
            border: none;
            border-radius: 8px;
            padding-top: 2px;
        }}
        QPushButton:hover:!checked:enabled {{
            background-color: {icon_color()}80;
        }}
        QPushButton:checked:enabled {{
            background-color: {icon_color()};
        }}
        QPushButton:checked:hover:enabled {{
            background-color: {input_bg_color()}C0;
        }}
        QPushButton:disabled {{
            background-color: #555555;
            color: #B0B0B0;
        }}
        """