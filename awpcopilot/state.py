# awpcopilot/state.py
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import List, Dict
import threading, json
from langchain_core.documents import Document

from awpcopilot.workflows.utils.utils import log_info

# thread-safe lock for concurrent access
_lock = threading.RLock() 

# data class to hold all relevant state for an audit process
@dataclass
class AuditState:
    scope: str | None = None
    areas: List[str] = field(default_factory=list)
    selected_frameworks: List[str] = field(default_factory=list)
    controls_by_area:  Dict[str, List[Document]] = field(default_factory=dict)
    worksteps_by_area: Dict[str, List[str]] = field(default_factory=dict)
    awp_is_complete: bool = False
    
    # return all areas that have no assigned controls
    def areas_without_controls(self) -> List[str]:
        return [a for a in self.areas if not self.controls_by_area.get(a)]
    
    # return all areas that already have assigned controls
    def areas_with_controls(self) -> List[str]:
        return [a for a in self.areas if self.controls_by_area.get(a)]

    # return all areas that have no assigned worksteps
    def areas_without_worksteps(self) -> List[str]:
        return [a for a in self.areas if not self.worksteps_by_area.get(a)]
    
    # return all areas that already have assigned worksteps
    def areas_with_worksteps(self) -> List[str]:
        return [a for a in self.areas if self.worksteps_by_area.get(a)]

# singleton state instance for global usage
_state = AuditState()

# global lock for synchronizing state access
_lock = threading.RLock()

# ---------- utility -------------------------------------------------------
# return the global state object
def get_state() -> AuditState:
    return _state

# return a serializable snapshot of the current state
def snapshot() -> dict:
    with _lock:
        raw = asdict(_state)
    return json.loads(json.dumps(raw, default=_json_encoder))

# set awp completion flag
def set_awp_is_complete(awp_is_complete: bool) -> None:
    with _lock:
        _state.awp_is_complete = awp_is_complete

# get awp completion flag
def get_awp_is_complete() -> bool:
    return _state.awp_is_complete

# ---------- scope ---------------------------------------------------------
# set the audit scope description
def set_scope(scope_description: str) -> None:
    with _lock:
        _state.scope = scope_description

# get the audit scope description
def get_scope() -> str:
    return _state.scope

# ---------- areas ---------------------------------------------------------
# replace the full list of areas
def set_areas(areas_list: List[str]) -> None:
    with _lock:
        _state.areas = list(areas_list)

# add a single area to the list
def add_area(area: str) -> None:
    with _lock:
        _state.areas.append(area)

# return all defined areas
def get_areas() -> List[str]:
    return _state.areas

# ---------- selected_frameworks ------------------------------------------
# return the list of selected frameworks
def get_selected_framework() -> List[str]:
    return _state.selected_frameworks

# replace the list of selected frameworks
def set_selected_framework(framework_list: List[str]) -> None:
    with _lock:
        _state.selected_frameworks = list(framework_list)

# append a new framework string to the list
def add_selected_framework_suffix(framework: str) -> None:
    with _lock:
            _state.selected_frameworks.append(framework)

# ---------- controls_by_area ---------------------------------------------
# replace the full list of controls for a given area
def set_controls_for_area(area: str, controls_list: List[Document]) -> None:
    with _lock:
        _state.controls_by_area[area] = list(controls_list)

# add a single control document to an area
def add_control_to_area(area: str, control: Document) -> None:
    with _lock:
        _state.controls_by_area.setdefault(area, []).append(control)

# return all controls for a given area
def get_controls_for_area(area_name: str) -> List[Document]:
    with _lock:
        return list(_state.controls_by_area.get(area_name, []))

# return list of areas with no controls
def get_areas_without_controls() -> List[str]:
    with _lock:
        return _state.areas_without_controls()

# return list of areas with controls
def get_areas_with_controls() -> List[str]:
    with _lock:
        return _state.areas_with_controls()

# ---------- worksteps_by_area --------------------------------------------
# replace the full list of worksteps for a given area
def set_worksteps_for_area(area: str, worksteps_list: List[str]) -> None:
    with _lock:
        _state.worksteps_by_area[area] = list(worksteps_list)

# add a single workstep to an area
def add_workstep_to_area(area: str, workstep: str) -> None:
    with _lock:
        _state.worksteps_by_area.setdefault(area, []).append(workstep)

# return all worksteps for a given area
def get_worksteps_for_area(area_name: str) -> List[str]:
    with _lock:
        return list(_state.worksteps_by_area.get(area_name, []))

# return list of areas with no worksteps
def get_areas_without_worksteps() -> List[str]:
    with _lock:
        return _state.areas_without_worksteps()

# return list of areas with worksteps
def get_areas_with_worksteps() -> List[str]:
    with _lock:
        return _state.areas_with_worksteps()

# ---------- logging_output ----------------------------------------------- 
# custom encoder to handle document objects during json serialization
def _json_encoder(obj):
        return {"page_content": obj.page_content, "metadata": obj.metadata,} if isinstance(obj, Document) else str(obj)

# log current state as compact json
def log_state():
    log_info(json.dumps(snapshot(), separators=(",", ":"), ensure_ascii=False))

# log current state in pretty printed format
def log_state_pretty() -> None:
    log_info("-" * 86)
    log_info(f"{'-' * 32} Current state object {'-' * 32}")
    for key, value in snapshot().items():
        log_info(f"{key}: {json.dumps(value, ensure_ascii=False, default=_json_encoder)}")
    log_info("-" * 86)
    log_info("-" * 86)

# remove a control document from an area by its framework and chunk id
def remove_control_from_area_by_uid(area: str, uid: str) -> None:
    log_info(f"start removing control from area {area} by uid:{uid}")
    if ":" not in uid:
        return

    fw, cid = uid.split(":", 1)

    with _lock:
        controls = _state.controls_by_area.get(area, [])
        filtered = [
            d for d in controls
            if not (
                d.metadata.get("framework") == fw
                and str(d.metadata.get("chunk_id")) == cid
            )
        ]
        if len(filtered) != len(controls):
            _state.controls_by_area[area] = filtered
    log_info("removed control")

# remove a workstep string from an area by its unique id
def remove_workstep_from_area_by_uid(area: str, uid: str) -> None:
    log_info(f"start removing workstep from area {area} by uid:{uid}")

    with _lock:
        worksteps = _state.worksteps_by_area.get(area, [])
        filtered = [
            ws for ws in worksteps
            if not (
                ws == uid
            )
        ]
        if len(filtered) != len(worksteps):
            _state.worksteps_by_area[area] = filtered
    log_info("removed workstep")