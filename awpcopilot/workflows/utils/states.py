# awpcopilot/core/memory/states.py
from __future__ import annotations
from typing import List, Dict, Literal
from pydantic import BaseModel, Field

# mixin to report which fields in a pydantic model are still empty/missing
class _MissingFieldsMixin(BaseModel):
    def missing_fields(self) -> List[str]:
        empty = lambda v: (isinstance(v, list) and not v) or (
            isinstance(v, str) and not v.strip()
        ) or (isinstance(v, dict) and not v)
        return [name for name, value in self.model_dump().items() if empty(value)]

# display order for scope fields in summaries or ui
FIELD_ORDER = [
        "objective", "in_scope", "out_scope", "audit_type",
        "areas", "reg_segment", "regulations", "frameworks"
    ]

# structured scope data captured during the scope definition stage
class Scope(BaseModel):
    objective: str = ""
    in_scope:  List[str] = []
    out_scope: List[str] = []
    audit_type: Literal["design effectiveness", "operating effectiveness", "application audit"] | None = None
    areas: List[str] = []
    reg_segment: str = ""
    regulations: List[str] = []
    frameworks: List[str] = []

    # quick readiness check to see if scope can be locked
    def ready_for_lock(self) -> bool:
        return all([
            self.objective,
            self.in_scope,
            self.audit_type,
            self.areas,
            self.reg_segment,
            self.regulations,
            self.frameworks,
        ])
        
    # list fields still missing according to the preferred order
    def missing_fields(self) -> list[str]:
        return [f for f in FIELD_ORDER if not getattr(self, f)]

    # build a compact human-readable summary of the scope
    def summary(self) -> str:
        """Human-readable scope for the approval step."""
        lines = [
            f"Objective: {self.objective}",
            f"In-scope: {', '.join(self.in_scope)}",
            f"Out-scope: {', '.join(self.out_scope) or '—'}",
            f"Audit type: {self.audit_type}",
            f"Areas: {', '.join(self.areas)}",
            f"Reg-segment: {self.reg_segment}",
            f"Regulations: {', '.join(self.regulations)}",
            f"Frameworks: {', '.join(self.frameworks)}",
        ]
        return "\n".join(lines)

# input artifacts and chosen frameworks for later stages
class Inputs(_MissingFieldsMixin):
    items: List[str] = Field(default_factory=list)
    frameworks: list[str] = [] 

# relevant facts grouped by originating input
class RelevantInfo(_MissingFieldsMixin):
    by_input: Dict[str, List[str]] = Field(default_factory=dict, description="key → list of relevant facts")

# consolidated topics distilled from relevant information
class Consolidation(_MissingFieldsMixin):
    topics: List[str] = Field(default_factory=list)

# worksteps generated for the audit work program
class Worksteps(_MissingFieldsMixin):
    steps: List[str] = Field(default_factory=list)

# full session state across all stages with helpers to reset and check completion
class SessionState(BaseModel):
    scope: Scope = Field(default_factory=Scope)
    scope_locked: bool = False
    scope_pending_approval: bool = False
    inputs: Inputs = Field(default_factory=Inputs)
    relevant: RelevantInfo = Field(default_factory=RelevantInfo)
    consolidation: Consolidation = Field(default_factory=Consolidation)
    worksteps: Worksteps = Field(default_factory=Worksteps)

    # reset all stage containers to their initial state
    def reset(self) -> None:
        self.scope = Scope()
        self.inputs = Inputs()
        self.relevant = RelevantInfo()
        self.consolidation = Consolidation()
        self.worksteps = Worksteps()

    # check if a given stage object has no missing fields
    def is_stage_complete(self, stage: str) -> bool:
        obj = getattr(self, stage)
        return isinstance(obj, _MissingFieldsMixin) and not obj.missing_fields()

# singleton-like session state instance used by the app
session_state = SessionState()