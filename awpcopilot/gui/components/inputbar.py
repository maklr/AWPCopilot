# awpcopilot/gui/input_bar.py
from __future__ import annotations

from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QKeyEvent, QFont
from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QTextEdit,
    QPushButton,
)

from awpcopilot.gui.theme import input_bg_color, icon_color, window_color

# widget providing a text input area with send button for chat messages
class InputBar(QWidget):
    # emitted when user submits a non-empty message
    submitted = Signal(str)

    _HEIGHT      = 60
    _MIN_LINES   = 2
    _MAX_LINES   = 10

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        # horizontal layout with text box and send button
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(4)

        # multi-line text box that grows with content
        self._edit = self._AutoGrowEdit(self._on_return_pressed)
        self._edit.setFixedHeight(self._HEIGHT)
        self._edit.setStyleSheet(self._edit_style())

        # send button with arrow icon/text
        self._send = QPushButton("↵")
        self._send.setFixedSize(self._HEIGHT, self._HEIGHT)
        self._send.setFont(QFont("Arial", 20))
        self._send.setStyleSheet(self._btn_style())
        self._send.clicked.connect(self._on_click_send)

        row.addWidget(self._edit, 1)
        row.addWidget(self._send)

    # lock input bar to prevent further editing/sending
    def lock(self):
        self._send.setDisabled(True)
        self._edit.setReadOnly(True)

    # unlock input bar and focus text box
    def unlock(self):
        self._send.setDisabled(False)
        self._edit.setReadOnly(False)
        self._edit.setFocus()

    # expose inner text edit widget
    @property
    def text_edit(self) -> QTextEdit:
        return self._edit

    # handle send button click
    def _on_click_send(self):
        self._emit_if_valid()

    # handle return/enter key press
    def _on_return_pressed(self):
        self._emit_if_valid()

    # check text validity, clear field and emit submitted signal
    def _emit_if_valid(self):
        text = self._edit.toPlainText().strip()
        if not text:
            return
        self._edit.clear()
        self._send.setDisabled(True)
        self.submitted.emit(text)

    # stylesheet for the text edit widget
    @staticmethod
    def _edit_style() -> str:
        return f"""
            QTextEdit {{
                background-color:{input_bg_color()};
                color:white;
                border-radius:8px;
                padding:6px 8px;
            }}
            QTextEdit QWidget#qt_scrollarea_viewport {{
                background-color:{input_bg_color()};
            }}
            QTextEdit QScrollBar:vertical {{
                background:{input_bg_color()};
                width:8px;
                margin:0;
            }}
            QTextEdit QScrollBar::handle:vertical {{
                background:{window_color()};
                border-radius:4px;
                min-height:24px;
            }}
            QTextEdit QScrollBar::add-page:vertical,
            QTextEdit QScrollBar::sub-page:vertical {{
                background:{input_bg_color()};
                height:0;
            }}
        """

    # stylesheet for the send button
    @staticmethod
    def _btn_style() -> str:
        return f"""
            QPushButton {{
                background-color:{input_bg_color()};
                color:white; border:none; border-radius:8px;
            }}
            QPushButton:hover {{
                background-color:{icon_color()};
                opacity:0.85;
            }}
        """

    # custom text edit that auto-adjusts its height with content
    class _AutoGrowEdit(QTextEdit):
        def __init__(self, send_cb) -> None:
            super().__init__()
            self._send_cb = send_cb
            self.setPlaceholderText("Ask a question…")
            self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            self.document().setDocumentMargin(4)
            self.textChanged.connect(self._update_height)
            QTimer.singleShot(0, self._update_height)

        # override key press to handle enter vs shift+enter
        def keyPressEvent(self, e: QKeyEvent):
            if e.key() in (Qt.Key_Return, Qt.Key_Enter):
                if e.modifiers() & Qt.ShiftModifier:
                    super().keyPressEvent(e)
                else:
                    self._send_cb()
                return
            super().keyPressEvent(e)

        # adjust height of the text box based on current content
        def _update_height(self):
            fm       = self.fontMetrics()
            line_h   = fm.lineSpacing()
            doc_h    = self.document().size().height()

            min_h    = InputBar._MIN_LINES * line_h
            max_h    = InputBar._MAX_LINES * line_h
            content  = max(min_h, min(doc_h, max_h))

            frame = self.frameWidth() * 2
            margin = self.document().documentMargin() * 2
            total_h = int(content + frame + margin)

            self.setVerticalScrollBarPolicy(
                Qt.ScrollBarAsNeeded if doc_h > max_h else Qt.ScrollBarAlwaysOff
            )
            self.setFixedHeight(total_h)