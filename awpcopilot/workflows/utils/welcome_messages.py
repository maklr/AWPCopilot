# awpcopilot/workflows/step_messages.py
from awpcopilot.workflows.utils.detect_lan import get_session_language
from awpcopilot.workflows.stages.stage01_scope_definition.prompt import get_welcome_message as get_welcome_message_sd
from awpcopilot.workflows.stages.stage02_framework_selection.prompt import get_welcome_message as get_welcome_message_fs
from awpcopilot.workflows.stages.stage03_relevance_filtering.prompt import get_welcome_message as get_welcome_message_rf
from awpcopilot.workflows.stages.stage04_workstep_development.prompt import get_welcome_message as get_welcome_message_wd

# return a welcome/intro message for the given stage and language
def get_step_message(stage_key: str, lan: str | None = None) -> str:
    # default to current session language if none provided
    if lan is None:
        lan = get_session_language()

    # Stage 01: Scope Definition
    if stage_key in ("Scope Definition", "01", "stage01_scope_definition"):
        return get_welcome_message_sd(lan)

    # Stage 02: Framework Selection
    if stage_key in ("Framework Selection", "02", "stage02_framework_selection"):
        return get_welcome_message_fs(lan)

    # Stage 03: Relevance Filtering
    if stage_key in ("Relevance Filtering", "03", "stage03_relevance_filtering"):
        return get_welcome_message_rf(lan)

    # Stage 04: Workstep Development
    if stage_key in ("Workstep Development", "04", "stage04_workstep_development"):
        return get_welcome_message_wd(lan)

    # unknown stage -> return empty string
    return ""