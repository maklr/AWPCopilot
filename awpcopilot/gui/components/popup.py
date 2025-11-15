# gui/components/popup.py
from PySide6.QtWidgets import QDialog, QWidget, QLabel, QVBoxLayout, QHBoxLayout, QPushButton
from PySide6.QtGui import QGuiApplication, QColor
from PySide6.QtCore import Qt
from awpcopilot.gui.theme import icon_color, input_bg_color, window_color

# simple popup dialog with a message and a single ok button
class PopupDialog(QDialog):
    def __init__(self, message: str, ok_text: str = "OK", parent=None):
        super().__init__(parent)
        # frameless, translucent background for custom styling
        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setModal(True)

        base = QColor(window_color())
        lighter = base.lighter(115).name()

        # container widget with rounded background
        container = QWidget(self)
        container.setObjectName("popup_container")
        container.setStyleSheet(f"""
            QWidget#popup_container {{
                background-color: {lighter};
                border-radius: 12px;
            }}
        """)

        # vertical layout with message label and ok button
        v = QVBoxLayout(container)
        v.setContentsMargins(20, 20, 20, 20)
        v.setSpacing(12)

        lbl = QLabel(message, container)
        lbl.setWordWrap(True)
        lbl.setStyleSheet("background: transparent; color: white;")
        v.addWidget(lbl)

        btn_ok = QPushButton(ok_text, container)
        btn_ok.clicked.connect(self.accept)
        btn_ok.setFixedHeight(36)
        btn_ok.setStyleSheet(f"""
            QPushButton {{
                background-color: {icon_color()};
                border-radius: 8px;
                padding: 0 16px;
                color: white;
            }}
        """)
        v.addWidget(btn_ok, alignment=Qt.AlignCenter)

        container.setMinimumWidth(400)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(container)

    # center the popup on screen when shown
    def showEvent(self, event):
        super().showEvent(event)
        screen_geo = QGuiApplication.primaryScreen().availableGeometry()
        dlg_geo = self.frameGeometry()
        dlg_geo.moveCenter(screen_geo.center())
        self.move(dlg_geo.topLeft())

# confirmation dialog with message, cancel and confirm buttons
class ConfirmDialog(QDialog):
    def __init__(
        self,
        message: str,
        confirm_text: str = "OK",
        cancel_text: str = "Abbrechen",
        parent=None
    ):
        super().__init__(parent)
        # frameless, translucent background for custom styling
        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setModal(True)

        base = QColor(window_color())
        lighter = base.lighter(115).name()

        # container widget with rounded background
        container = QWidget(self)
        container.setObjectName("confirm_container")
        container.setStyleSheet(f"""
            QWidget#confirm_container {{
                background-color: {lighter};
                border-radius: 12px;
            }}
        """)

        v = QVBoxLayout(container)
        v.setContentsMargins(20, 20, 20, 20)
        v.setSpacing(12)

        lbl = QLabel(message, container)
        lbl.setWordWrap(True)
        lbl.setStyleSheet("background: transparent; color: white;")
        v.addWidget(lbl)

        # horizontal layout for cancel and confirm buttons
        h = QHBoxLayout()
        h.addStretch()

        btn_cancel = QPushButton(cancel_text, container)
        btn_cancel.clicked.connect(self.reject)
        btn_cancel.setFixedHeight(36)
        btn_cancel.setStyleSheet(f"""
            QPushButton {{
                background-color: {input_bg_color()};
                border-radius: 8px;
                padding: 0 16px;
                color: white;
            }}
        """)
        h.addWidget(btn_cancel)

        btn_confirm = QPushButton(confirm_text, container)
        btn_confirm.clicked.connect(self.accept)
        btn_confirm.setFixedHeight(36)
        btn_confirm.setStyleSheet(f"""
            QPushButton {{
                background-color: {icon_color()};
                border-radius: 8px;
                padding: 0 16px;
                color: white;
            }}
        """)
        h.addWidget(btn_confirm)

        v.addLayout(h)
        container.setMinimumWidth(400)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(container)

    # center the dialog on screen when shown
    def showEvent(self, event):
        super().showEvent(event)
        screen_geo = QGuiApplication.primaryScreen().availableGeometry()
        dlg_geo = self.frameGeometry()
        dlg_geo.moveCenter(screen_geo.center())
        self.move(dlg_geo.topLeft())