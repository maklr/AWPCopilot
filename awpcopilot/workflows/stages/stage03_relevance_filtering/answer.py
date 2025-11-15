# awpcopilot/workflows/stages/stage03_relevance_filtering/answer.py
from typing import Dict, List
from langchain_core.documents import Document
from awpcopilot.state import add_control_to_area, get_areas, log_state_pretty, set_selected_framework
from awpcopilot.workflows.stages.stage03_relevance_filtering.pipeline.retrieve_controls_for_all_frameworks import controls_for_area_all_frameworks
from awpcopilot.workflows.utils.utils import log_info
from awpcopilot.workflows.utils.normalize_area_name import normalize_area_name


# name of the current workflow stage used for routing and ui display
STAGE_KEY = "Relevance Filtering"
# special tag used to signal the gui that the response contains control data payload
SPECIAL_TAG_CONTROLS = "__DO_nOt_reSpOnnnnD__CONTROL__"


# handles a user-provided area: validates, normalizes, retrieves controls, updates state, and signals ui
def answer(area_input: str) -> str:
    log_info(f"User provided the area {area_input} to extract the controls...")
    if not _area_exists(area_input):
        log_info(f"Provided area is not part of the selected areas from Scope Selection")
        available = "\n".join("• " + a for a in get_areas())
        return (
            f"The area \'*{area_input}*\' is not in your current area list.\n\n"
            "Please choose one of the following areas:\n"
            f"{available}"
        )
    
    log_info(f"Normalizing and converting the area to title format...")
    area_input = normalize_area_name(area_input)
    
    # retrieve relevant control documents for this area from all loaded frameworks
    docs_per_fw: Dict[str, List[Document]] = controls_for_area_all_frameworks(area_input)
    log_info(f"Retrieved controls, adding it to session state...")
    # add each retrieved control to the session state under the chosen area
    for lst in docs_per_fw.values():
        for doc in lst:
            add_control_to_area(area_input, doc)
    log_state_pretty()
    log_info("Returning SPECIAL_TAG together with area GUI knows which ")
    # return the special tag followed by the normalized area for downstream ui handling
    return SPECIAL_TAG_CONTROLS + f"\n{area_input}"


# checks whether the provided area exists in the current normalized area list
def _area_exists(area_input: str) -> bool:
    wanted = normalize_area_name(area_input)
    return any(normalize_area_name(a) == wanted for a in get_areas())