# awpcopilot/gui/widgets/title_bar.py
from __future__ import annotations
from typing import Dict, Iterable, Set

from PySide6.QtCore import Qt, Signal, QPoint
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QLabel, QMenu, QWidget

from awpcopilot.gui.theme import input_bg_color, icon_color, model_name_color
from awpcopilot.workflows.utils.utils import log_info

# title bar widget showing app name and current llm selection
class TitleBar(QLabel):
    # signal emitted when a new model is chosen
    model_chosen = Signal(str)
    COMPANY_PLACEHOLDER = "Your Company Model (not installed)"

    def __init__(
        self,
        llm_choices: Dict[str, object],
        current_name: str,
        parent: QWidget | None = None,
        disabled_items: Iterable[str] | None = None,
    ):
        super().__init__(parent)
        self._llm_choices = llm_choices
        self._disabled: Set[str] = set(disabled_items or [])
        self.setTextFormat(Qt.RichText)
        self.setTextInteractionFlags(Qt.LinksAccessibleByMouse)
        self.setOpenExternalLinks(False)
        self.setStyleSheet("font-weight:600; padding-left:4px;")
        self.linkActivated.connect(self._on_link_clicked)
        self._set_html(current_name)

    # show model selection menu when link is clicked
    def _on_link_clicked(self, _href: str):
        menu = QMenu(self)
        for display_name in self._llm_choices:
            label = display_name + (" (not installed)" if display_name in self._disabled else "")
            act = QAction(label, self)
            if display_name in self._disabled:
                act.setEnabled(False)
            act.triggered.connect(lambda _, d=display_name: self._choose(d))
            menu.addAction(act)
            menu.addSeparator()

        # add placeholder for custom/company model
        act = QAction(self.COMPANY_PLACEHOLDER, self)
        act.triggered.connect(lambda _, d=self.COMPANY_PLACEHOLDER: self._choose(d))
        menu.addAction(act)    
        
        # style dropdown menu
        menu.setStyleSheet(f"""
            QMenu {{
                background-color:{input_bg_color()};
                border:none; border-bottom-left-radius:8px; border-bottom-right-radius:8px;
                padding:4px 0;
            }}
            QMenu::item {{ color:white; padding:4px 16px; }}
            QMenu::item:selected {{ background-color:{icon_color()}80; }}
        """)

        # calculate position next to title text
        x = self.fontMetrics().horizontalAdvance("AWPCopilot ") + 8
        pos = self.mapToGlobal(QPoint(x, self.height() + 5))
        menu.exec(pos)

    # emit signal when a model is chosen
    def _choose(self, display_name: str):
        self.model_chosen.emit(display_name)

    # update displayed model name
    def update_name(self, new_name: str):
        self._set_html(new_name)

    # set html text for label with current model highlighted
    def _set_html(self, model_name: str):
        self.setText(
            f"<span style='color:white;'>AWPCopilot&nbsp;</span>"
            f"<a href='select_model' style='color:{model_name_color()};"
            f"text-decoration:none; white-space:nowrap;'>"
            f"{model_name}&nbsp;<span style='font-size:0.8em; vertical-align:middle;'>&#x25BE;</span>"
            "</a>"
        )