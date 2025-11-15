# awpcopilot/gui/chat_window.py
from PySide6.QtGui import QPalette, QColor, QGuiApplication
from PySide6.QtWidgets import QMainWindow, QWidget, QHBoxLayout
from awpcopilot.gui.pages.chat_page import ChatPage
from awpcopilot.gui.components.sidebar import SideBar
from awpcopilot.gui.theme import window_color

# main application window that hosts sidebar and chat page
class ChatWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        # set window title and default size
        self.setWindowTitle("AWP Copilot")
        self.resize(1024, 768)

        # configure window palette
        pal = QPalette()
        pal.setColor(QPalette.Window, QColor(window_color()))
        pal.setColor(QPalette.WindowText, QColor("white"))
        self.setPalette(pal)

        # create layout with sidebar and main chat page
        container = QWidget()
        hbox = QHBoxLayout(container)
        self.sidebar = SideBar()
        self.page = ChatPage(sidebar=self.sidebar)

        hbox.addWidget(self.sidebar)
        hbox.addWidget(self.page, 1)

        self.setCentralWidget(container)

    # center the window on the primary screen when shown
    def showEvent(self, event):
        super().showEvent(event)
        screen_geo = QGuiApplication.primaryScreen().availableGeometry()
        win_geo = self.frameGeometry()
        win_geo.moveCenter(screen_geo.center())
        self.move(win_geo.topLeft())