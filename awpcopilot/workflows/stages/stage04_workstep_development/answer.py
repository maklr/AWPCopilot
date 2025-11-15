# awpcopilot/workflows/stages/stage06_workstep_development/answer.py
import re
from typing import Dict, List
from langchain_core.documents import Document
from awpcopilot.workflows.stages.stage03_relevance_filtering.pipeline.retrieve_controls_for_all_frameworks import controls_for_area_all_frameworks
from awpcopilot.workflows.stages.stage04_workstep_development.pipeline.generate_worksteps_for_an_area_from_controls import generate_worksteps_for_area
from awpcopilot.state import get_areas, get_areas_with_controls, get_areas_without_worksteps, get_scope, set_worksteps_for_area, log_state_pretty, get_controls_for_area
from awpcopilot.workflows.utils.utils import log_info
from awpcopilot.workflows.utils.normalize_area_name import normalize_area_name

# name of the current workflow stage used for routing and ui
STAGE_KEY = "Workstep Development"
# special tag that tells the ui the payload contains worksteps for an area
SPECIAL_TAG_WORKSTEPS = "__DO_nOt_reSpOnnnnD__WORKSTEP__"


# orchestrates workstep generation for a given area: validates input, gathers controls, calls generator, updates state, and signals ui
def answer(area_name: str) -> str:
    log_info(f"Getting the stored scope and controls for {area_name} to start creating custom worksteps...") 
    if not _area_exists(area_name):
        log_info(f"Provided area is not part of the selected areas from Scope Selection")
        available = "\n".join("• " + a for a in get_areas())
        return (
            f"The area \'*{area_name}*\' is not in your current area list.\n\n"
            "Please choose one of the following areas:\n"
            f"{available}"
        )
        
    # normalize area to canonical title style to avoid duplicates and mismatches
    log_info(f"Normalizing and converting the area to title format...")
    area_name = normalize_area_name(area_name)
    
    # fetch current audit scope and previously retrieved controls for this area
    audit_scope = get_scope()
    docs_for_area: List[Document] = get_controls_for_area(area_name)
    if docs_for_area == []:
        # if no controls exist, present the areas that do have controls
        with_controls = get_areas_with_controls()
        log_info(f"Got empty list of controls for {area_name}")
        message = (
            f"No controls are stored for the area '{area_name}'. "
            "Please check the spelling or choose a different area.\n\n"
            "Controls are currently available for the following areas:\n"
            + "\n".join(f"• {a}" for a in with_controls)
        )
        return message
    
    # generate tailored worksteps for the area given the scope and controls
    log_info(f"Generating worksteps for area \'{area_name}\' and scope \'{audit_scope}\'")
    worksteps = generate_worksteps_for_area(
        audit_scope,
        area_name,
        docs_for_area,
    )
    log_info(f"Generated {len(worksteps)} worksteps and returning them...")

    # store generated worksteps in session state and emit special tag for ui handling
    set_worksteps_for_area(area_name, worksteps)
    log_state_pretty()
    log_info("Returning SPECIAL_TAG together with area GUI knows which ")
    return SPECIAL_TAG_WORKSTEPS + f"\n{area_name}"


# checks whether the provided area exists in the selected areas (case/format insensitive)
def _area_exists(area_name: str) -> bool:
    wanted = normalize_area_name(area_name)
    return any(normalize_area_name(a) == wanted for a in get_areas())