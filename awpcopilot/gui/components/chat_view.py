# awpcopilot/gui/chat_view.py
from __future__ import annotations
import math
from typing import List

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QWidget,
    QScrollArea,
    QVBoxLayout,
    QFrame,
)

from awpcopilot.gui.theme import icon_color
from awpcopilot.gui.components.bubbles import ChatBubble, LoadingBubble, CheckboxBubble

# main widget that contains and manages all chat bubbles, scroll area and loader
class ChatView(QWidget):
    BUBBLE_WIDTH_RATIO = 0.65
    BUBBLE_WIDTH_MAX   = 600
    # signal emitted when a checkbox bubble is toggled
    checkbox_changed = Signal(str, bool)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        # setup scrollable container for chat bubbles
        self._scroll = QScrollArea()
        self._scroll.setFrameShape(QFrame.NoFrame)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self._scroll.setWidgetResizable(True)

        # style vertical scrollbar
        self._scroll.verticalScrollBar().setStyleSheet(
            f"""
            QScrollBar:vertical {{
                background: transparent; width: 8px; margin: 4px 2px 4px 0;
            }}
            QScrollBar::handle:vertical {{
                background: {icon_color()}80; border-radius: 4px; min-height: 24px;
            }}
            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical,
            QScrollBar::add-page:vertical,
            QScrollBar::sub-page:vertical {{ background: none; height: 0; }}
            """
        )

        # auto-scroll to bottom when new bubbles are added
        self._scroll.verticalScrollBar().rangeChanged.connect(
            lambda _min, max_: self._scroll.verticalScrollBar().setValue(max_)
        )

        # container widget and layout for all chat elements
        self._container = QWidget()
        self._layout    = QVBoxLayout(self._container)
        self._layout.addStretch()
        self._scroll.setWidget(self._container)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(self._scroll)

        self._checkbox_bubbles: List[CheckboxBubble] = []
        self._loading_widget: LoadingBubble | None = None

    # add a plain chat bubble (user or ai message)
    def add_message(self, text: str, from_user: bool):
        max_w = self._bubble_max_width()
        bubble = ChatBubble(text, from_user, max_width=max_w)
        self._layout.insertWidget(
            self._layout.count() - 1, bubble, 0, Qt.AlignRight if from_user else Qt.AlignLeft
        )
        return bubble
    
    # add a chat bubble with a checkbox for user selection
    def add_checkbox_bubble(self, text: str, uid: str, *, checked: bool = True):
        max_w = self._bubble_max_width()
        bubble = CheckboxBubble(text, max_w, uid, checked=checked)
        bubble.toggled.connect(self.checkbox_changed)
        self._checkbox_bubbles.append(bubble)
        self._layout.insertWidget(
            self._layout.count() - 1, bubble, 0, Qt.AlignLeft
        )
        return bubble

    # display a loading bubble animation
    def show_loader(self):
        if self._loading_widget:
            return
        self._loading_widget = LoadingBubble()
        self._layout.insertWidget(
            self._layout.count() - 1, self._loading_widget, 0, Qt.AlignLeft
        )

    # hide the loading bubble animation
    def hide_loader(self):
        if not self._loading_widget:
            return
        self._layout.removeWidget(self._loading_widget)
        self._loading_widget.deleteLater()
        self._loading_widget = None

    # clear all chat and checkbox bubbles
    def clear(self):
        for w in self._container.findChildren(ChatBubble):
            self._layout.removeWidget(w)
            w.deleteLater()

        for w in self._container.findChildren(CheckboxBubble):
            self._layout.removeWidget(w)
            w.deleteLater()

        self._checkbox_bubbles.clear()

    # handle resize events and update bubble widths accordingly
    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        self._resize_bubbles()
        
    # calculate maximum allowed bubble width depending on view width
    def _bubble_max_width(self) -> int:
        view_w = self._scroll.viewport().width()
        return min(self.BUBBLE_WIDTH_MAX, int(view_w * self.BUBBLE_WIDTH_RATIO))

    # resize all bubbles to fit new viewport size
    def _resize_bubbles(self):
        max_w = self._bubble_max_width()
        for bubble in self._container.findChildren(ChatBubble):
            doc_max = max_w - 2 * bubble.PADDING_H
            doc = bubble.document()
            doc.setTextWidth(doc_max)

            total_h = int(doc.size().height()) + 2 * bubble.PADDING_V
            ideal_w = doc.idealWidth()
            eff_w   = min(ideal_w, doc_max)
            total_w = math.ceil(eff_w) + 2 * bubble.PADDING_H
            bubble.setFixedSize(total_w, total_h)