# awpcopilot/gui/chat_page.py
from __future__ import annotations
from typing import List, Optional
from PySide6.QtCore import Qt, QThreadPool, QEvent
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import QWidget, QVBoxLayout
from awpcopilot.adapters.factory import list_llm_adapters, set_current_llm, get_adapters, llm_availability
from awpcopilot.gui.services.handle_special_ai_submit import run_ai_special_handlers
from awpcopilot.gui.services.handle_special_user_submit import run_special_handlers
from awpcopilot.gui.theme import window_color
from awpcopilot.state import get_areas, get_awp_is_complete, get_scope, get_state
from awpcopilot.workflows.utils.detect_lan import set_session_language_by_text
from awpcopilot.workflows.utils.utils import log_info
from awpcopilot.workflows.utils.welcome_messages import get_step_message
from awpcopilot.gui.components.chat_view import ChatView
from awpcopilot.gui.components.stepbar import StepBar 
from awpcopilot.gui.components.titlebar import TitleBar 
from awpcopilot.gui.components.inputbar import InputBar
from awpcopilot.gui.services.answer_worker import AnswerWorker
from awpcopilot.gui.services.history_store import HistoryStore

# main chat page that integrates step bar, title bar, chat view and input bar
class ChatPage(QWidget):
    def __init__(self, *, sidebar):
        super().__init__()
        self.sidebar = sidebar
        self.sidebar.hide_upload_button()
        self.setFocusPolicy(Qt.StrongFocus)
        self.setStyleSheet(f"background-color: {window_color()};")

        # thread pool for async worker tasks
        self.pool = QThreadPool.globalInstance()
        self._llm_choices = list_llm_adapters()

        outer = QVBoxLayout(self)

        # setup step bar at top
        self._initStepBar(outer)
        self._update_step_states() 
        self.sidebar.frameworks_changed.connect(self._update_step_states)

        # history of conversation per step
        self.history = HistoryStore(maxlen=40)
        self._current_context: Optional[str] = None

        # setup title bar with model selector
        self._initTitleBar(outer) 
        
        # main chat view for messages
        self.chat_view = ChatView()
        outer.addWidget(self.chat_view, 1)
        self.chat_view.checkbox_changed.connect(self._on_checkbox_changed)
        
        self._current_area: str | None = None

        # input bar for user text input
        self.input_bar = InputBar()
        self.input_bar.submitted.connect(self._on_user_submit)
        outer.addWidget(self.input_bar)

    # create step bar with defined workflow steps
    def _initStepBar(self, outer: QVBoxLayout) -> list[str]:
        step_names = [
            "Scope Definition",
            "Framework Selection",
            "Relevance Filtering",
            "Workstep Development",
        ]

        self.step_bar = StepBar(step_names)
        self.step_bar.step_selected.connect(self._on_step_changed)
        outer.addWidget(self.step_bar)

        return step_names

    # handle step changes and update sidebar visibility accordingly
    def _on_step_changed(self, step: str | None):
        self._current_context = step
        if step == "Framework Selection":
            self.sidebar.show_upload_button()
            self.sidebar.show_file_list()
        elif step == "Workstep Development" and get_awp_is_complete():
            self.sidebar.show_download_button()
        else:
            self.sidebar.hide_upload_button()
            self.sidebar.hide_file_list()
            self.sidebar.hide_download_button()
        self._reload_chat_from_history()
        if step and not self.history.load(step):
            starter = get_step_message(step)
            if starter:
                self.chat_view.add_message(starter, False)
                self.history.append(step, starter, False)
        self._update_step_states()

    # initialize title bar with model selection and availability
    def _initTitleBar(self, outer: QVBoxLayout):
        _, current = get_adapters()
        availability = llm_availability()
        disabled = {name for name, ok in availability.items() if not ok}
        self.title_bar = TitleBar(self._llm_choices, current.model_name, disabled_items=disabled)
        self.title_bar.model_chosen.connect(self._on_model_selected)
        outer.addWidget(self.title_bar)
        
    # handle model selection changes
    def _on_model_selected(self, display_name: str):
        log_info(f"Model selected {display_name}, checking availability...")
        availability = llm_availability()
        if display_name != TitleBar.COMPANY_PLACEHOLDER:   
            if availability.get(display_name, True):
                log_info(f"Setting model {display_name}")
                set_current_llm(display_name)
                log_info(f"Updating title {display_name}")
                _, current = get_adapters()
                self.title_bar.update_name(current.model_name)

    # reload conversation history into chat view for current step
    def _reload_chat_from_history(self):
        self.chat_view.clear()
        for entry in self.history.load(self._current_context):
            if entry.is_checkbox:
                self.chat_view.add_checkbox_bubble(entry.text, entry.uid, checked=bool(entry.checked))
            else:
                self.chat_view.add_message(entry.text, entry.is_user)
        
    # disable all step buttons
    def _disable_step_buttons(self):
        if hasattr(self, "step_bar"):
            self.step_bar.disable()

    # enable all step buttons
    def _enable_step_buttons(self):
        if hasattr(self, "step_bar"):
            self.step_bar.enable()
            
    # return current step name
    def _current_step(self) -> str | None:
        return self.step_bar.current_step() if hasattr(self, "step_bar") else None

    # handle user submitting a message
    def _on_user_submit(self, question: str):
        if run_special_handlers(self, question):
            return
    
        set_session_language_by_text(question)
        mode = self._current_step()

        self.input_bar.lock()
        self._disable_step_buttons()

        self.chat_view.add_message(question, True)
        self.history.append(self._current_context, question, True)
        self.chat_view.show_loader()

        worker = AnswerWorker(question, mode)
        worker.finished.connect(self._on_ai_response)
        self.pool.start(worker)
        
        self._update_step_states()
        
    # handle ai response from worker
    def _on_ai_response(self, response: str):
        self.chat_view.hide_loader()
        
        if run_ai_special_handlers(self, response):
            return
        
        self.chat_view.add_message(response, False)
        self.history.append(self._current_context, response, False)
        self.input_bar.unlock()
        
        # auto populate areas into input bar after scope definition
        if (get_scope() != None) and (self._current_step() == "Scope Definition"):
            areas = get_areas()
            if areas:
                bullet_text = "\n".join("• " + area for area in areas)
                edit = self.input_bar.text_edit
                edit.clear()
                edit.insertPlainText(bullet_text)
                edit.setFocus()
                
        self._enable_step_buttons()
        self._update_step_states()
        
    # update which steps are enabled based on state
    def _update_step_states(self):
        s = get_state()
        scope_ok = bool(s.scope and s.scope.strip())
        areas_ok = bool(s.areas)
        fw_ok = bool(s.selected_frameworks)
        controls_ok = areas_ok and all(s.controls_by_area.get(a) for a in s.areas)

        self.step_bar.set_enabled("Scope Definition", True)
        self.step_bar.set_enabled("Framework Selection", scope_ok and areas_ok)
        self.step_bar.set_enabled("Relevance Filtering", scope_ok and areas_ok and fw_ok)
        self.step_bar.set_enabled("Workstep Development", scope_ok and areas_ok and fw_ok and controls_ok)
        
    # handle checkbox state changes from chat view
    def _on_checkbox_changed(self, uid: str, checked: bool):
        log_info(f"checkbox change detected from uid:{uid} and new status is {checked}")
        self.history.update_checkbox(self._current_context, uid, checked)
        
    # resize handler (currently only calls parent)
    def resizeEvent(self, event):
        super().resizeEvent(event)
            
    # custom key handling to forward keys to input bar when appropriate
    def keyPressEvent(self, event: QKeyEvent):
        mods = event.modifiers()
        key  = event.key()

        if key == Qt.Key_V and (mods & Qt.ControlModifier):
            if not self.input_bar.text_edit.hasFocus():
                self.input_bar.text_edit.setFocus()
            self.input_bar.text_edit.paste()
            return

        is_clean_mod  = mods in (Qt.NoModifier, Qt.ShiftModifier)
        is_text_key   = bool(event.text())
        is_control_key = key in (
            Qt.Key_Return, Qt.Key_Enter,
            Qt.Key_Backspace, Qt.Key_Delete
        )

        if event.type() == QEvent.KeyPress and is_clean_mod and (is_text_key or is_control_key):
            if not self.input_bar.text_edit.hasFocus():
                self.input_bar.text_edit.setFocus()
            self.input_bar.text_edit.keyPressEvent(event)
            return

        super().keyPressEvent(event)   