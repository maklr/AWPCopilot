from typing import List
from langchain.prompts import FewShotPromptTemplate, PromptTemplate
from langchain_core.language_models import BaseLanguageModel
from awpcopilot.workflows.utils.utils import log_info
from awpcopilot.adapters.factory import get_adapters


# example scopes and their corresponding audit areas used to guide the llm
AREA_EXAMPLES = [
    {
        "scope": (
            "Audit of a IT application that seeks to confirm the adequate and effective IT "
            "operations and IT security processes are established. This includes Change "
            "Management, Patch Management, User Access Management, Disaster Recovery & "
            "Business Continuity, Vulnerability Management"
        ),
        "areas": "Change Management. Patch Management. User Access Management. Disaster "
        "Recovery & Business Continuity. Vulnerability Management",
    },
    {
        "scope": (
            "The audit will assess risks to the organization that may arise in the context "
            "of the organizations cyber defense operations. This includes also the interfaces "
            "to the Security function and the used external service providers."
        ),
        "areas": "Information Security Incident Management. Data Loss Prevention & Detection."
        " Vulnerability Management. Cyber Thread Intelligence. Penetration Testing",
    },
    {
        "scope": (
            "Audit of the security of industrial Internet of Things devices used in a manufacturing "
            "plant. The review includes network segmentation, firmware management, monitoring, and "
            "physical safeguards."
        ),
        "areas": (
            "Network Segmentation. Firmware & Patch Management. "
            "Real-Time Monitoring & Alerting. Physical Security. Vendor Support & End-of-Life Management"
        ),
    },
    {
        "scope": (
            "The review will assess third party risk management practices. This includes the selection, "
            "onboarding, monitoring, and termination of external service providers that process "
            "confidential data."
        ),
        "areas": (
            "Vendor Selection & Due Diligence. Contract & SLA Management. Ongoing Performance Monitoring. "
            "Security & Privacy Controls at Vendors. Offboarding & Data Return or Destruction. SOC Reporting"
        ),
    },
    {
        "scope": (
            "Audit of enterprise project management processes to ensure IT projects are delivered on time, "
            "within budget, and meet quality and security requirements. The scope covers demand management, "
            "resource allocation, and benefit realisation."
        ),
        "areas": (
            "Project Governance Framework. Budget & Resource Management. Schedule & Milestone Tracking. "
            "Quality Assurance & Testing"
        ),
    },
]

# few-shot prompt template to instruct the llm on how to derive audit areas
_area_prompt = FewShotPromptTemplate(
    examples=AREA_EXAMPLES,
    example_prompt=PromptTemplate(
        input_variables=["scope", "areas"],
        template="Audit scope: {scope}\nAudit areas: {areas}",
    ),
    prefix=(
        "You are an experienced internal auditor. "
        "Derive a list of general audit areas from the provided audit scope. "
        "An area is a thematic group that an internal auditor can later assess "
        "by conducting a set of steps to assess risks in that area."
        "Separate areas with periods, use noun phrases. Write out abbreviations."
    ),
    suffix="Audit scope: {scope}\nAudit areas:",
    input_variables=["scope"],
)


# function that uses the llm to generate audit areas from a given scope
def derive_audit_areas(scope: str) -> List[str]:
    log_info(f"Called derive_audit_areas with Scope: \"{scope}\"")
    # get adapters and extract the llm
    _, llm = get_adapters()
    log_info(f"Call LLM: {llm}")
    # generate raw audit areas string from the llm
    areas_str = llm.generate(_area_prompt.format_prompt(scope=scope)).strip()
    log_info(f"LLM generated the following areas: \"{areas_str}\"")
    # remove a possible "audit areas:" prefix from the result
    prefix = "audit areas:"
    if areas_str.lower().startswith(prefix):
        areas_str = areas_str[len(prefix):].strip()
    # split the areas by period, trim whitespace, and filter out empty entries
    return [a.strip() for a in areas_str.split(".") if a.strip()]