# awpcopilot/workflows/stages/stage02_framework_selection/answer.py
from awpcopilot.workflows.stages.stage02_framework_selection.pipeline.generating_framework_suggestions_based_on_scope_and_context import generate_framework_suggestions_based_on_context
from awpcopilot.state import get_areas, get_scope
from awpcopilot.workflows.utils.utils import log_info

# key that identifies the current workflow stage name
STAGE_KEY = "Framework Selection"

# function that generates framework suggestions based on user question, scope, and areas
def answer(question: str) -> str:
    log_info(f"Generating framework suggestions...")
    # generate suggestions using current scope and areas from the state
    suggestions = generate_framework_suggestions_based_on_context(question, get_scope(), get_areas())
    log_info("Returning the suggested frameworks to the user...")
    return suggestions