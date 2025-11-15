from __future__ import annotations
from typing import Dict, List
from langchain.prompts import FewShotPromptTemplate, PromptTemplate
from awpcopilot.adapters.factory import get_adapters
from awpcopilot.workflows.stages.stage03_relevance_filtering.pipeline.retrieve_controls_for_all_frameworks import controls_for_area_all_frameworks
from awpcopilot.workflows.utils.utils import log_info, setup_logging
from langchain_core.documents import Document


# few-shot examples that teach the llm how to turn controls into concrete audit worksteps
_WORKSTEP_FEWSHOT = [
    {
        "scope": (
            "Audit of an IT application focused on change, patch and release "
            "management processes."
        ),
        "area": "Change Management",
        "controls": (
            "- 8.32 Change management (ISO 27002): Changes to information "
            "processing facilities and information systems must follow a formal, "
            "documented change-management process that covers impact assessment, "
            "authorisation, testing, deployment, records, emergency procedures, "
            "and updates to documentation and continuity plans.\n"
            "- ID.RA-07 (NIST CSF): Changes and exceptions are managed, assessed "
            "for risk impact, recorded and tracked."
        ),
        "steps": (
            "1. Review the documented change-management policy and verify it "
            "covers authorisation, risk assessment, testing and rollback.\n"
            "2. Check a sample of normal and emergency changes for evidence of "
            "documented risk impact assessments and formal approval.\n"
            "3. Confirm that test results and rollback plans are attached to all "
            "major change tickets.\n"
            "4. Verify that change-record logs include date, owner, risk rating "
            "and implementation status.\n"
            "5. Ensure stakeholders are notified of approved changes according to "
            "the communication plan.\n"
            "6. Check that operating documentation and business-continuity plans "
            "are updated after implementation.\n"
            "(ISO 27002 8.32; NIST CSF ID.RA-07)"
        ),
    },
    {
        "scope": (
            "Audit of supplier contract management and supply-chain risk governance "
            "for the organisation’s critical cloud and SaaS providers."
        ),
        "area": "Supplier Contract Management",
        "controls": (
            "- 5.22 Monitoring, review and change management of supplier services, Control: Control The organization should regularly monitor, review, evaluate and manage change in supplier information security practices and service delivery.",
            "- 5.22 Monitoring, review and change management of supplier services, Guidance: Guidance Monitoring, review and change management of supplier services should ensure the information security terms and conditions of the agreements are complied with, information security incidents and problems are managed properly and changes in supplier services or business status do not affect service delivery. This should involve a process to manage the relationship between the organization and the supplier to: a) monitor service performance levels to verify compliance with the agreements; b) monitor changes made by suppliers including: 1) enhancements to the current services offered; 2) development of any new applications and systems; 3) modifications or updates of the supplier’s policies and procedures; 4) new or changed controls to resolve information security incidents and to improve information security; c) monitor changes in supplier services including: 1) changes and enhancement to networks; 2) use of new technologies; 3) adoption of new products or newer versions or releases; 4) new development tools and environments; 5) changes to physical location of service facilities; 6) change of sub-suppliers; 7) sub-contracting to another supplier; d) review service reports produced by the supplier and arrange regular progress meetings as required by the agreements; e) conduct audits of suppliers and sub-suppliers, in conjunction with review of independent auditor’s reports, if available and follow-up on issues identified; f) provide information about information security incidents and review this information as required by the agreements and any supporting guidelines and procedures; g) review supplier audit trails and records of information security events, operational problems, failures, tracing of faults and disruptions related to the service delivered; h) respond to and manage any identified information security events or incidents; i) identify information security vulnerabilities and manage them; j) review information security aspects of the supplier’s relationships with its own suppliers; k) ensure that the supplier maintains sufficient service capability together with workable plans designed to ensure that agreed service continuity levels are maintained following major service failures or disaster (see 5.29, 5.30, 5.35, 5.36, 8.14); l) ensure that suppliers assign responsibilities for reviewing compliance and enforcing the requirements of the agreements; m) evaluate regularly that the suppliers maintain adequate information security levels. The responsibility for managing supplier relationships should be assigned to a designated individual r team. Sufficient technical skills and resources should be made available to monitor that the requirements of the agreement, in particular the information security requirements, are being met. Appropriate actions should be taken when deficiencies in the service delivery are observed.",
            "- 5.19 Information security in supplier relationships, Control: Control Processes and procedures should be defined and implemented to manage the information security risks associated with the use of supplier’s products or services.",
            "- 5.20 Addressing information security within supplier agreements, Control: Control Relevant information security requirements should be established and agreed with each supplier based n the type of supplier relationship.",
            "- GV.SC-06: Planning and due diligence are performed to reduce risks before entering into formal supplier or other third-party relationships",
            "- GV.SC-07: The risks posed by a supplier, their products and services, and other third parties are understood, recorded, prioritized, assessed, responded to, and monitored ver the course of the relationship",
            "- GV.SC-05: Requirements to address cybersecurity risks in supply chains are established, prioritized, and integrated into contracts and other types of agreements with suppliers and other relevant third parties",
            "- ID.RA-10: Critical suppliers are assessed prior to acquisition",
            "- ID.AM-04: Inventories of services provided by suppliers are maintained",
            "- Cybersecurity Supply Chain Risk Management (GV.SC): Cyber supply chain risk management processes are identified, established, managed, monitored, and improved by rganizational stakeholders",
            "- GV.SC-10: Cybersecurity supply chain risk management plans include provisions for activities that occur after the conclusion of a partnership or service agreement",
            "- PR.PS-01: Configuration management practices are established and applied",
            "- GV.SC-04: Suppliers are known and prioritized by criticality",
            "- GV.SC-02: Cybersecurity roles and responsibilities for suppliers, customers, and partners are established, communicated, and coordinated internally and externally",
            "- GV.SC-09: Supply chain security practices are integrated into cybersecurity and enterprise risk management programs, and their performance is monitored throughout the technology product and service life cycle",
            "- GV.SC-08: Relevant suppliers and other third parties are included in incident planning, response, and recovery activities",

        ),
        "steps": (
            "1. Confirm that a current list of suppliers and services exists and that suppliers are prioritised by business and security criticality\n"
            "2. Check that risk assessments, planning documents and formal approvals are completed before engaging or acquiring critical suppliers\n"
            "3. Ensure contracts for high-risk suppliers include defined security requirements, roles and responsibilities, incident-response obligations, change-notification duties and termination provisions\n"
            "4. Confirm that the organisation assesses and approves significant supplier changes—including sub-supplier additions, location moves and technology upgrades—and updates risk records accordingly \n"
            "5. Review evidence of periodic audits or independent assurance reports for suppliers and sub-suppliers, and follow-up tracking of any findings\n"
            "6. Verify that configuration-management practices are applied to supplier-provided platforms or services and that documented rollback/contingency measures exist"
        ),
    },
]

# prompt that instructs the llm to output imperative, concise worksteps given scope, area, and relevant controls
_workstep_prompt = FewShotPromptTemplate(
    examples=_WORKSTEP_FEWSHOT,
    example_prompt=PromptTemplate(
        input_variables=["scope", "area", "controls", "steps"],
        template=(
            "Scope: {scope}\n"
            "Area: {area}\n"
            "Controls:\n{controls}\n"
            "Worksteps:\n{steps}"
        ),
    ),
    prefix=(
        "You are an experienced internal IT and information security auditor.\n"
        "Your task is to formulate the actionable worksteps that can be assessed during the audit engagement. "
        "Based on the scope and the area we are currently covering, transform the given "
        "control statements that have been selected as relevant to the scope and area, into concise, "
        "actionable internal-audit work-steps (1–8 bullet points). "
        "Each step must start with an imperative verb (Verify, Check, "
        "Inspect, Review, Confirm, Test, Assess, Validate, ...). Use short sentences."
    ),
    suffix=(
        "Scope: {scope}\n"
        "Area: {area}\n"
        "Relevant controls:\n"
        "{controls}\n"
        "Work-steps:"
    ),
    input_variables=["scope", "area", "controls"],
)  


# generates up to max_steps audit worksteps for an area using selected controls and the current scope
def generate_worksteps_for_area(scope: str, area: str, docs: List[Document], *, max_steps: int = 8) -> List[str]:

    log_info(f"Creating work-steps for area '{area}'")

    # build a compact controls block combining hierarchical path and control text
    control_lines: List[str] = []
    for doc in docs:
        hier = doc.metadata.get("hier_path", "").strip()
        txt = doc.page_content.strip()
        control_lines.append(f"- {hier}: {txt}")
    controls_block = "\n".join(control_lines) if control_lines else "- None found -"

    # call the llm with the formatted prompt to obtain raw worksteps text
    _, llm = get_adapters()
    raw = llm.generate(
        _workstep_prompt.format_prompt(
            scope=scope,
            area=area,
            controls=controls_block,
        )
    ).strip()

    # parse the llm output and keep the first max_steps bullet/numbered lines
    steps: List[str] = []
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        # recognise "1. ", "• ", "-" etc. and strip the bullet prefix
        if line[0].isdigit() or line[0] in "-•*":
            step_text = line.lstrip("0123456789. •-").strip()
            if step_text:
                steps.append(step_text)
        if len(steps) >= max_steps:
            break

    log_info(f"Generated {len(steps)} work-steps for area '{area}'")
    return steps



# simple local harness to exercise the generator and print a sample result
if __name__ == "__main__":
    setup_logging()
    scope = (
        "Audit of a finance platform focusing on change, access and "
        "business-continuity controls."
    )
    for s in generate_worksteps_for_area("Access management", scope):
        print("-", s)