# awpcopilot/gui/sidebar.py
from pathlib import Path
from typing import List
from shutil import copyfile

from PySide6.QtCore import Qt, QSize, Signal, QPoint
from PySide6.QtGui import QPixmap, QIcon, QColor, QBrush, QPainter
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QStyle,
    QSizePolicy,
    QFileDialog,
    QToolTip,
    QListWidget,
    QListWidgetItem,
    QFrame,
    QListView,
)
from awpcopilot.adapters.factory import get_adapters
from awpcopilot.gui.services.download_audit_work_program_excel import save_awp_excel_via_dialog
from awpcopilot.state import add_selected_framework_suffix, get_selected_framework, set_selected_framework
from awpcopilot.workflows.utils.detect_lan import get_session_language
from awpcopilot.gui.services.handle_user_file_upload import handle_user_file_upload
from awpcopilot.gui.theme import (
    window_color,
    icon_color,
    input_bg_color,
    ai_color,
    ACCENT,
)
from awpcopilot.config import VECTORSTORE_DIR_WITHOUT_EMB_NAME, ICON_DIR
from awpcopilot.workflows.utils.utils import log_info

# default and active color definitions for sidebar ui
_ACTIVE_BG  = ai_color()
_ACTIVE_FG  = "white"
_DEFAULT_BG = "#575555"
_DEFAULT_FG = "white" 

# candidate icon paths for the app logo in the sidebar
_ICON_CANDIDATES = [
    ICON_DIR / "icon_round.png",
    ICON_DIR / "awp.ico",
    ICON_DIR / "awp.icns",
]

# icons for upload/download actions
_UPLOAD_ICON = ICON_DIR / "upload.png"
_DOWNLOAD_ICON = ICON_DIR / "download.png"

# try loading a custom icon or fallback to default file icon
def _load_custom_icon(p: Path) -> QIcon:
    if p.exists():
        return QIcon(str(p))
    style = QApplication.instance().style() if QApplication.instance() else QWidget().style()
    return style.standardIcon(QStyle.SP_FileIcon)

# load pixmap of one of the candidate icons
def _load_icon_pixmap(size: int = 48) -> QPixmap:
    for path in _ICON_CANDIDATES:
        if path.exists():
            return QIcon(str(path)).pixmap(size, size)
    raise FileNotFoundError("no icon found under icons/awp.*")

# sidebar widget that provides app logo, file list, and upload/download buttons
class SideBar(QWidget):
    frameworks_changed = Signal()
    def __init__(self) -> None:
        super().__init__()
        global _sidebar_instance
        _sidebar_instance = self
        self.setFixedWidth(72)
        self.setStyleSheet(f"background-color: {window_color()};") 
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 12, 4, 12)

        # app logo at top
        icon_lbl = QLabel(alignment=Qt.AlignCenter)
        icon_lbl.setPixmap(_load_icon_pixmap(size=60))
        layout.addWidget(icon_lbl, alignment=Qt.AlignTop | Qt.AlignHCenter)
        
        layout.addStretch(1)

        # list of available frameworks (vectorstores)
        self._file_list = self._create_file_list()
        layout.addWidget(self._file_list, alignment=Qt.AlignHCenter)

        # upload button for user documents
        self._upload_btn = self._create_upload_button()
        layout.addWidget(self._upload_btn, alignment=Qt.AlignBottom | Qt.AlignHCenter)
        
        # download button for awp excel export
        self._download_btn = self._create_download_button()
        layout.addWidget(self._download_btn, alignment=Qt.AlignBottom | Qt.AlignHCenter)
        
        self._populate_file_list()

    # toggle visibility of upload button
    def show_upload_button(self) -> None:
        self._upload_btn.setVisible(True)

    def hide_upload_button(self) -> None:
        self._upload_btn.setVisible(False)

    # toggle visibility of download button
    def show_download_button(self) -> None:
        self._download_btn.setVisible(True)

    def hide_download_button(self) -> None:
        self._download_btn.setVisible(False)

    # toggle visibility of framework list
    def show_file_list(self) -> None:
        self._populate_file_list()
        self._file_list.setVisible(True)

    def hide_file_list(self) -> None:
        self._file_list.setVisible(False)

    # create styled list widget for showing frameworks
    def _create_file_list(self) -> QListWidget:
        lw = QListWidget()
        lw.setFixedWidth(60)
        lw.setVisible(False)
        lw.setViewMode(QListWidget.ListMode)
        lw.setFlow(QListView.TopToBottom)
        lw.setWrapping(False)
        lw.setMovement(QListView.Static)
        lw.setSpacing(6)
        lw.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        lw.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        lw.setFrameShape(QFrame.NoFrame)
        lw.setMouseTracking(True)
        lw.itemEntered.connect(self._on_item_hover)
        lw.setSelectionMode(QListWidget.MultiSelection)

        accent = ACCENT
        gray = "#575555"
        lw.setStyleSheet(
            f"""
            QListWidget {{
                font-size: 8px;
            }}
            QListWidget::item {{
                background: {gray};
                color: white;
                border-radius: 6px;
                padding: 2px;
                margin: 0;
            }}
            QListWidget::item:selected:active {{
                background: {accent};
                color: white;
            }}
            QListWidget::item:selected:!active {{
                background: {accent};
                color: white;
            }}
            QListWidget::item:selected {{
                background: {accent};
                color: white;
            }}
            QScrollBar:vertical {{
                background: transparent;
                width: 8px;
                margin: 4px 2px 4px 0;
            }}
            QScrollBar::handle:vertical {{
                background: {icon_color()}80;
                border-radius: 4px;
                min-height: 24px;
            }}
            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical,
            QScrollBar::add-page:vertical,
            QScrollBar::sub-page:vertical {{
                background: none;
                height: 0;
            }}
            """
        )

        lw.itemClicked.connect(self._on_file_clicked)
        return lw

    # fill list widget with frameworks from vectorstore metadata
    def _populate_file_list(self) -> None:
        self._file_list.clear()
        embedding_model, _ = get_adapters()
        active_fw = get_selected_framework()

        def _add_tile(name: str) -> None:
            item = QListWidgetItem(name)
            item.setTextAlignment(Qt.AlignCenter)
            item.setSizeHint(QSize(56, 24))
            item.setData(Qt.UserRole, name)
            item.setToolTip(name)
            self._file_list.addItem(item)
            if name in active_fw:
                item.setSelected(True)

        list_file = (VECTORSTORE_DIR_WITHOUT_EMB_NAME / embedding_model.model_name / "present_list.txt")

        if list_file.exists():
            with list_file.open("r", encoding="utf-8") as f:
                for raw_line in f:
                    stripped = raw_line.strip()
                    if stripped:
                        _add_tile(stripped)
                        
        self._file_list.scrollToBottom()
        
        count = self._file_list.count()
        if count > 0:
            row_h = self._file_list.sizeHintForRow(0)
            spacing = self._file_list.spacing()
            frame = self._file_list.frameWidth() * 2
            bugfix = 1
            total_h = row_h * (count + bugfix) + spacing * (count - 1) + frame
            self._file_list.setFixedHeight(total_h)
            self._file_list.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        else:
            self._file_list.setFixedHeight(0)

    # toggle frameworks when list items are clicked
    def _on_file_clicked(self, item: QListWidgetItem) -> None:
        log_info("Click on framework button received")
        name = item.text()
        current_active_frameworks = get_selected_framework().copy()
        
        if name in current_active_frameworks:
            log_info(f"Removing framework {name} from session state")
            current_active_frameworks.remove(name)
            item.setSelected(False)
        else:
            log_info(f"Adding framework {name} to session state")
            current_active_frameworks.append(name)
            item.setSelected(True)
            
        set_selected_framework(current_active_frameworks)
        log_info("Active frameworks:\'" + ", ".join(get_selected_framework())+ "\'.")
        self.frameworks_changed.emit()
        
    # show tooltip with full filename on hover
    def _on_item_hover(self, item: QListWidgetItem) -> None:
        full_name = Path(item.data(Qt.UserRole)).name
        rect = self._file_list.visualItemRect(item)
        global_pos = self._file_list.viewport().mapToGlobal(
            rect.topRight() + QPoint(4, 0)
        )
        QToolTip.showText(global_pos, full_name, self._file_list, rect)
    
    # create styled upload button
    def _create_upload_button(self) -> QPushButton:
        btn = QPushButton()
        btn.setIcon(_load_custom_icon(_UPLOAD_ICON))
        btn.setFixedSize(60, 60)
        btn.setIconSize(QSize(20, 20)) 
        btn.setCursor(Qt.PointingHandCursor)
        btn.setCheckable(False)
        ln = get_session_language()
        tooltip = "Upload file" if ln == "en" else "Datei hochladen"
        btn.setToolTip(tooltip)

        btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {input_bg_color()};
                color: white;
                border: none;
                border-radius: 8px;
                padding-top: 2px;
            }}
            QPushButton:hover {{
                background-color: {icon_color()}80;
            }}
            QPushButton:pressed {{
                background-color: {icon_color()};
            }}
        """
        )

        btn.clicked.connect(self._on_upload_clicked)
        return btn
    
    # handler for upload button
    def _on_upload_clicked(self) -> None:
        handle_user_file_upload(self)
        self._populate_file_list()
        
    # create styled download button
    def _create_download_button(self) -> QPushButton:
        btn = QPushButton()
        btn.setIcon(_load_custom_icon(_DOWNLOAD_ICON))
        btn.setFixedSize(60, 60)
        btn.setIconSize(QSize(20, 20))
        btn.setCursor(Qt.PointingHandCursor)
        btn.setCheckable(False)
        ln = get_session_language()
        btn.setToolTip("Download file" if ln == "en" else "Datei herunterladen")
        btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {input_bg_color()};
                color: white;
                border: none;
                border-radius: 8px;
                padding-top: 2px;
            }}
            QPushButton:hover {{
                background-color: {icon_color()}80;
            }}
            QPushButton:pressed {{
                background-color: {icon_color()};
            }}
            """
        )
        btn.clicked.connect(self._on_download_clicked)
        return btn

    # handler for download button
    def _on_download_clicked(self) -> None:
        log_info("download initiated")
        save_awp_excel_via_dialog(self)
             
# global reference to current sidebar instance
_sidebar_instance: SideBar | None = None

# helper to fetch currently active files from sidebar
def get_active_files() -> list[str]:
    if _sidebar_instance is None:
        return []
    return _sidebar_instance.active_files