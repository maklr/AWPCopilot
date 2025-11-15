# awpcopilot/gui/services/handle_special_user_submit.py
from awpcopilot.state import (
    set_areas,
    remove_control_from_area_by_uid,
    remove_workstep_from_area_by_uid,
    get_areas_without_controls,
    get_areas_without_worksteps,
    log_state_pretty,
    set_awp_is_complete,
)
from awpcopilot.workflows.utils.utils import log_info
from awpcopilot.workflows.utils.normalize_area_name import normalize_area_name

# helper to add text to chat view and history
def _add_to_chat_and_history(context, text: str, is_user: bool) -> None:
    context.chat_view.add_message(text, is_user)
    context.history.append(context._current_context, text, is_user)

# generic handler for confirming checkbox-based selections (controls or work steps)
def _process_checkbox_confirmation(
    *,
    context,
    question: str,
    current_step: str,
    expected_phrase: str,
    remove_fn,
    missing_fn,
    entity_label: str
) -> bool:
    if context._current_step() != current_step:
        return False
    if question != expected_phrase:
        return False

    # echo user confirmation into chat
    _add_to_chat_and_history(context, question, True)

    # collect unchecked items from bubbles and remove them from state
    unchecked = [b.uid for b in context.chat_view._checkbox_bubbles if not b.is_checked()]
    for uid in unchecked:
        remove_fn(context._current_area, uid)
        log_info(f"Removed {uid} from area {context._current_area}")

    if unchecked:
        log_state_pretty()

    # check if there are areas still missing entities
    missing_areas = missing_fn()
    log_info("Based on missing areas the next message is presented...")
    if not missing_areas:
        # all areas have entities
        if entity_label.lower() == "controls":
            validation = (
                "The selected controls were saved.\n"
                "All areas now have controls assigned. "
                "Please switch to **Work Steps** to continue."
            )
        elif entity_label.lower() == "work steps":
            validation = (
                "The selected work steps were saved.\n"
                "All areas now have work steps assigned. "
                "Your audit work program is complete and can now be downloaded."
            )
            set_awp_is_complete(True)
            context.sidebar.show_download_button()
        else:
            log_info("ERROR! This should not have happened in the special user submit handling")
    else:
        validation = (
            f"The selected {entity_label} were saved.\n"
            "Please provide me the next area you want to continue with.\n\n"
            f"For the following areas we are still missing {entity_label}:\n\n"
            + "\n".join("• " + area for area in missing_areas)
        )

    _add_to_chat_and_history(context, validation, False)
    return True

# handle user adjusting scope areas by providing bullet list
def handle_user_area_adjustment(context, question: str) -> bool:
    if context._current_step() != "Scope Definition":
        return False

    lines = [l.strip() for l in question.splitlines()]
    if not lines or not all(l.startswith("• ") for l in lines):
        return False

    _add_to_chat_and_history(context, question, True)

    areas = [l[2:].strip() for l in lines]
    clean_areas = [normalize_area_name(area) for area in areas]
    set_areas(clean_areas)
    log_state_pretty()
    msg = (
        "The following areas were saved:\n\n"
        f"{'\n'.join('• ' + area for area in clean_areas)}\n\n"
        "Please proceed to the Framework Selection state."
    )
    _add_to_chat_and_history(context, msg, False)
    return True

# handle confirmation of selected controls
def handle_user_control_adjustment(context, question: str) -> bool:
    if context._current_area is None:
        return False

    return _process_checkbox_confirmation(
        context=context,
        question=question,
        current_step="Relevance Filtering",
        expected_phrase="Let's continue with the selected controls for the current area.",
        remove_fn=remove_control_from_area_by_uid,
        missing_fn=get_areas_without_controls,
        entity_label="controls",
    )

# handle confirmation of selected work steps
def handle_user_workstep_adjustment(context, question: str) -> bool:
    if context._current_area is None:
        return False

    return _process_checkbox_confirmation(
        context=context,
        question=question,
        current_step="Workstep Development",
        expected_phrase="Let's continue with the selected work steps for the current area.",
        remove_fn=remove_workstep_from_area_by_uid,
        missing_fn=get_areas_without_worksteps,
        entity_label="work steps",
    )

# ordered list of special user submit handlers
SPECIAL_HANDLERS = [
    handle_user_area_adjustment,
    handle_user_control_adjustment,
    handle_user_workstep_adjustment,
]

# run all special handlers until one returns true
def run_special_handlers(context, question: str) -> bool:
    return any(h(context, question) for h in SPECIAL_HANDLERS)