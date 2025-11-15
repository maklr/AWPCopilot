# awpcopilot/workflows/stages/stage01_scope_definition/answer.py
from __future__ import annotations
from typing import List
from awpcopilot.workflows.stages.stage01_scope_definition.pipeline.generate_audit_areas_from_scope import derive_audit_areas
from awpcopilot.state import set_areas, set_scope, log_state_pretty
from awpcopilot.workflows.utils.utils import log_info
from awpcopilot.workflows.utils.normalize_area_name import normalize_area_name


# key that identifies the current stage of the workflow
STAGE_KEY = "Scope Definition"

# minimum number of words required for a valid scope description
_MIN_WORDS = 10
# minimum number of characters required for a valid scope description
_MIN_CHARS = 80


# helper function to check if the provided text is too short
def _too_short(text: str) -> bool:
    return len(text.strip()) < _MIN_CHARS or len(text.split()) < _MIN_WORDS

# main function to process the scope description and generate audit areas
def answer(question: str) -> str:
    
    # if the scope description is too short, return a message asking for more detail
    if _too_short(question):
        return (
            "It looks like your description is quite brief. "
            "To define a solid audit scope I need a few sentences covering the "
            "system or process in scope, relevant boundaries, stakeholders and "
            "the main audit objectives.\n\n"
            "Please expand your description and send it again."
        )
    
    # log and store the provided scope in the session state
    log_info(f"Setting session scope to: {question}")
    set_scope(question)
    
    # derive audit areas from the scope description
    areas_unclean = derive_audit_areas(question)
    # normalize the derived area names
    areas = [normalize_area_name(area) for area in areas_unclean]
        
    # log and store the processed audit areas in the session state
    log_info(f"Setting session areas to: {areas}")
    set_areas(areas)
    
    # log the full state of the session in a readable format
    log_state_pretty()
    
    # format the derived audit areas into a user-facing message
    area_formatted_list = (
        "I have derived the following audit areas from your scope:\n\n"
        + '\n'.join('• ' + area for area in areas) +
        "\n\n"
        "I have also copied this list into the message box below. "
        "Please feel free to rename any area, delete ones you do not need, "
        "or add new areas that are missing. \n"
        "When you send the revised list back, I will lock it in and use it as the foundation "
        "for the next steps: selecting frameworks, mapping their controls, and generating the detailed work steps."
    )
    
    # log that the response is being returned to the user
    log_info("Returning the created areas to the user...")
    return area_formatted_list