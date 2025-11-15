# gui/services/handle_special_ai_submit.py
from typing import List, Callable
from langchain_core.documents import Document
from awpcopilot.gui.components.bubbles import make_uid_doc, make_uid_str
from awpcopilot.state import get_controls_for_area, get_worksteps_for_area
from awpcopilot.workflows.stages.stage03_relevance_filtering.answer import SPECIAL_TAG_CONTROLS
from awpcopilot.workflows.stages.stage04_workstep_development.answer import SPECIAL_TAG_WORKSTEPS

# helper to add a normal message bubble and persist it in history
def _add(context, text: str, is_user: bool = False) -> None:
    context.chat_view.add_message(text, is_user)
    context.history.append(context._current_context, text, is_user)

# display a set of items as checkbox bubbles in the chat view
def _display_checkbox_bubbles(*, context, area: str, items, intro_text: str, uid_func: Callable, follow_up_prompt: str) -> None:
    # add introductory explanation message
    _add(context, intro_text.format(area=area))

    # add each item as a checkbox bubble
    for item in items:
        if isinstance(item, Document):
            hier = item.metadata.get("reference", "").strip()
            txt = item.page_content.strip()
            bubble_text = f"**{hier}**: {txt}"
        else:
            bubble_text = item.strip()

        uid = uid_func(item)
        context.chat_view.add_checkbox_bubble(bubble_text, uid)
        context.history.append(
            context._current_context, bubble_text, False,
            is_checkbox=True, checked=True, uid=uid
        )

    # prepare input bar for follow up
    context.input_bar.unlock()
    context._current_area = area
    edit = context.input_bar.text_edit
    edit.clear()
    edit.insertPlainText(follow_up_prompt)
    edit.setFocus()
    context._enable_step_buttons()

# handle ai response tagged as control selection
def _handle_controls_response(context, response: str) -> None:
    area = response[len(SPECIAL_TAG_CONTROLS):].lstrip("\n").strip()
    items = get_controls_for_area(area)
    _display_checkbox_bubbles(
        context=context,
        area=area,
        items=items,
        intro_text=(
            "I have identified the following controls as potentially relevant "
            "for the selected area '{area}'. Please deselect any controls you "
            "do not wish to keep."
        ),
        uid_func=make_uid_doc,
        follow_up_prompt="Let's continue with the selected controls for the current area.",
    )

# handle ai response tagged as workstep generation
def _handle_worksteps_response(context, response: str) -> None:
    area = response[len(SPECIAL_TAG_WORKSTEPS):].lstrip("\n").strip()
    items = get_worksteps_for_area(area)
    _display_checkbox_bubbles(
        context=context,
        area=area,
        items=items,
        intro_text=(
            "I have generated the following work steps based on the selected "
            "controls for the area '{area}'. Please deselect any steps you do "
            "not wish to keep."
        ),
        uid_func=make_uid_str,
        follow_up_prompt="Let's continue with the selected work steps for the current area.",
    )

# mapping of special response tags to their handler functions
AI_SPECIAL_HANDLERS = {
    SPECIAL_TAG_CONTROLS: _handle_controls_response,
    SPECIAL_TAG_WORKSTEPS: _handle_worksteps_response,
}

# run special handler if response matches a known tag
def run_ai_special_handlers(context, response: str) -> bool:
    for tag, handler in AI_SPECIAL_HANDLERS.items():
        if response.startswith(tag):
            handler(context, response)
            return True
    return False