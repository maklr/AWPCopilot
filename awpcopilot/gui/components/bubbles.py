# awpcopilot/gui/bubbles.py
from __future__ import annotations
from html import escape
import math
import re
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QTextDocument, QTextOption
from PySide6.QtWidgets import QTextBrowser, QFrame, QLabel, QVBoxLayout, QCheckBox, QWidget, QHBoxLayout, QSizePolicy
from langchain_core.documents import Document
from awpcopilot.gui.theme import user_color, ai_color

# vertical padding constant used across bubbles
_PADDING_V = 10

# chat bubble widget to display user or ai text with styled background
class ChatBubble(QTextBrowser):
    PADDING_H = _PADDING_V
    PADDING_V = _PADDING_V

    def __init__(self, text: str, is_user: bool, max_width: int):
        super().__init__()
        max_width = max_width - 2 * self.PADDING_H
        
        self.setReadOnly(True)
        self.setFrameShape(QFrame.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        # configure word wrapping inside the text document
        opt = self.document().defaultTextOption()
        opt.setWrapMode(QTextOption.WrapAtWordBoundaryOrAnywhere)
        self.document().setDefaultTextOption(opt)

        # set width and content
        self.document().setTextWidth(max_width)
        self.setHtml(self._md_to_html(text))

        # apply bubble colors depending on user/ai role
        self.setStyleSheet(
            f"background-color: {user_color() if is_user else ai_color()}; color: white;"
            f"padding: {self.PADDING_V}px {self.PADDING_H}px; "
            "border-radius: 15px;"
        )

        # compute fixed size based on document content
        doc_height  = int(self.document().size().height())
        total_h   = doc_height + 2 * self.PADDING_V
        
        effective_w= min(self.document().idealWidth(), max_width)
        total_w    = math.ceil(effective_w) + 2 * self.PADDING_H
        
        self.setFixedSize(total_w, total_h)

        self.setAlignment(Qt.AlignLeft)
    
    # naive markdown to html conversion for bold/italic text
    def _md_to_html(self, s: str) -> str:
        h = escape(s).replace("\n", "<br/>")
        h = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", h)
        h = re.sub(r"(?<!\*)\*(?!\*)(.+?)\*(?!\*)", r"<i>\1</i>", h)
        return h 

# animated bubble to indicate the ai is thinking/typing
class LoadingBubble(QLabel):
    def __init__(self):
        super().__init__("...")  
        self.setAlignment(Qt.AlignCenter)
        self.setStyleSheet(
            f"background-color: {ai_color()}; color: white;"
            "padding: 8px 12px; border-radius: 15px;"
        )
        fm = self.fontMetrics()
        text_w = fm.horizontalAdvance("....")
        total_w = text_w + 2 * ChatBubble.PADDING_H
        self.setFixedWidth(total_w)

        # animation states for simple dot animation
        self._states = ["﹒...",".﹒..", "..﹒.", "...﹒", "....", "...."]
        self._idx    = 0

        # timer to update animation
        self._timer = QTimer(self)
        self._timer.setTimerType(Qt.PreciseTimer)
        self._timer.timeout.connect(self._next)
        self._timer.start(250)  

    # advance to next animation state
    def _next(self):
        self._idx = (self._idx + 1) % len(self._states)
        self.setText(self._states[self._idx])
        
# composite bubble that contains a checkbox next to the message
class CheckboxBubble(QWidget):
    PADDING_V = _PADDING_V + 4
    SPACING   = 4
    toggled = Signal(str, bool)

    def __init__(self, text: str, max_width: int, _uid: str, *, checked: bool = True):
        super().__init__()
        
        self._uid = _uid

        # setup checkbox
        self._cb = QCheckBox()
        self._cb.setChecked(checked)
        self._cb.toggled.connect(self._on_toggled)

        # inner chat bubble shown beside the checkbox
        inner_bubble = ChatBubble(text, is_user=False, max_width=max_width)

        # wrapper to align checkbox vertically
        cb_wrapper = QWidget()
        vbox = QVBoxLayout(cb_wrapper)
        vbox.setContentsMargins(0, 0, 0, 0)
        vbox.setSpacing(0)

        vbox.addSpacing(self.PADDING_V)
        vbox.addWidget(self._cb, 0, Qt.AlignLeft | Qt.AlignTop)
        vbox.addStretch()  

        # horizontal layout: checkbox on the left, bubble on the right
        hbox = QHBoxLayout(self)
        hbox.setContentsMargins(0, 0, 0, 0)
        hbox.setSpacing(self.SPACING)
        hbox.addWidget(cb_wrapper)
        hbox.addWidget(inner_bubble)

        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self._inner_bubble = inner_bubble

    # return current state of the checkbox
    def is_checked(self) -> bool:
        return self._cb.isChecked()

    # programmatically change checkbox state
    def set_checked(self, value: bool) -> None:
        self._cb.setChecked(value)
        
    def is_checked(self) -> bool:
        return self._cb.isChecked()
        
    @property
    def uid(self) -> str:
        return self._uid
    
    # emit signal when checkbox is toggled
    def _on_toggled(self, checked: bool):
        self.toggled.emit(self._uid, checked)
    
# create unique id string for a document based on framework and chunk id
def make_uid_doc(doc: Document) -> str:
    fw   = doc.metadata.get("framework", "unknown")
    cid  = doc.metadata.get("chunk_id")
    return f"{fw}:{cid}" 

# passthrough: for string input return as uid
def make_uid_str(doc: str) -> str:
    return doc