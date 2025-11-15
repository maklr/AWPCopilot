# awpcopilot/workflows/stages/stage03_relevance_filtering/pipeline/generate_synthetic_area_from_area.py
from typing import List
from langchain.prompts import FewShotPromptTemplate, PromptTemplate
from awpcopilot.adapters.factory import get_adapters
from awpcopilot.workflows.utils.utils import log_info, setup_logging

# few-shot pairs mapping broad areas to neutral, control-like phrasings
_AREAS_FEWSHOT: List[dict] = [
    {
        "area": "Change Management",
        "control": "changes and change management are managed",
    },
    {
        "area": "Supplier Management",
        "control": "supplier, vendors, third parties and supplier management are managed",
    },
    {
        "area": "Monitoring",
        "control": "activities are monitored and monitoring is managed",
    },
    {
        "area": "Physical Security",
        "control": "physical locations and parameters are secured and securely managed",
    },
    {
        "area": "Access Management",
        "control": "access, user access and access management are managed",
    },
    {
        "area": "Vendor Management",
        "control": "vendors, supplier, third parties and vendor management are managed",
    },
    {
        "area": "Incident Response",
        "control": "incidents are responded and incident response is managed",
    },
    {
        "area": "Third Party Risk",
        "control": "risks originating from third parties, vendors and suppliers are managed and risk is addressed",
    },
    {
        "area": "Network Segregation",
        "control": "networks and network segregation are managed and networks are segregated",
    },
]

# prompt template that nudges the llm to rewrite an area as a concise, neutral control statement
_area_expansion_prompt = FewShotPromptTemplate(
    examples=_AREAS_FEWSHOT,
    example_prompt=PromptTemplate(
        input_variables=["area", "control"],
        template="Area: {area}\n"
                 "Control: {control}",
    ),
    prefix=(
        "You are a cybersecurity framework analyst.\n"
        "You are part of a retrieval pipeline and the goal is to get area "
        "descriptions closer to a control formulation without adding information"
        "Rewrite the given audit area as a concise neutral control statement.\n"
    ),
    suffix="Area: {area}\nControl:",
    input_variables=["area"],
)

# rewrites a given area into a control-like sentence; falls back to a generic form if llm output is empty
def generate_synthetic_area_from_area(area: str) -> str:
    log_info(f"Starting synthetic control-rewriter for area: {area!r}")
    _, llm = get_adapters()

    prompt = _area_expansion_prompt.format_prompt(area=area)
    raw = llm.generate(prompt).strip()

    control_line = next((ln.strip() for ln in raw.splitlines() if ln.strip()), "")
    
    if not control_line:
        control_line = f"{area.lower()} are managed"
        log_info(f"Fallback creating own description: {control_line!r}")

    log_info(f"LLM-Output for original area {area!r} => {control_line!r}")
    return control_line


# simple manual test harness to preview the rewriter with several inputs
if __name__ == "__main__":
    #setup_logging()
    tests_old = ["Access Management", "Vendor Management", "Incident Response", "Third Party Risk", "Network Segregation"]
    tests = ["Patch Management", "DR & BCM", "Disaster Recovery", "Business Continuity", "Penetration Testing"]    
    for t in tests:
        print(t, "→", generate_synthetic_area_from_area(t))