from typing import List, Dict, Tuple
from langchain.prompts import FewShotPromptTemplate, PromptTemplate
from langchain_core.documents import Document
from langchain_core.language_models import BaseLanguageModel
from awpcopilot.adapters.factory import get_adapters

# ---------------------------------------------------------------------------
# Framework suggestion based on scope
# ---------------------------------------------------------------------------

# few-shot examples mapping scopes and areas to recommended frameworks
_FEWSHOTS = [
    {
        "scope": (
            "Operational resilience audit for the European banking subsidiary "
            "of GlobalBank AG. Focus on ICT risk, incident response and "
            "third-party outsourcing (EU Regulation 2022/2554 – DORA)."
        ),
        "areas": "ICT Risk Management, Incident Response, Third-Party Management",
        "frameworks": "EU DORA (Regulation 2022/2554), ISO/IEC 27001/2, NIST CSF 2.0, your internal Policies",
    },
    {
        "scope": (
            "Audit of customer personal data processing in the CRM SaaS "
            "platform. Objective: compliance with EU GDPR for data subject "
            "rights, data retention and cross-border transfers."
        ),
        "areas": "Data Protection, Data Retention, Access Management",
        "frameworks": "EU GDPR, ISO/IEC 27001/2, NIST CSF 2.0, your internal Policies",
    },
    {
        "scope": (
            "Annual assurance audit. Client requires certification against "
            "ISO/IEC 27001 and ISO/IEC 27002. Review of ISMS, asset management "
            "and cryptography controls."
        ),
        "areas": "ISMS, Asset Management, Cryptography",
        "frameworks": "ISO/IEC 27001/2, NIST CSF 2.0, your internal Policies",
    },
]

# template describing how each few-shot example should be formatted
_EXAMPLE_PROMPT = PromptTemplate(
    input_variables=["scope", "areas", "frameworks"],
    template=(
        "Scope: {scope}\n"
        "Areas: {areas}\n"
        "Frameworks: {frameworks}"
    ),
)

# prompt template that uses few-shot learning to guide the llm in generating framework suggestions
_framework_suggestion_prompt = FewShotPromptTemplate(
    examples=_FEWSHOTS,
    example_prompt=_EXAMPLE_PROMPT,
    prefix=(
        "Act as an experienced IT and cyber-risk auditor.\n"
        "You are an chatbot that should provide suggestions to the user.\n"
        "Based on the given scope and areas, propose the best-matching "
        "frameworks, standards or regulations to serve as references (like e.g. ISO, COBIT, ITIL, DORA, NIST CSF, NIS 2, MaRisk, GDPR).\n"
        "Include NIST CSF 2.0 and ISO/IEC 27002.\n"
        "User question: \"{question}\"\n"
        "---- Few-shot examples ----"
    ),
    suffix=(
        "Scope: {scope}\n"
        "Areas: {areas}\n"
        "Frameworks:"
    ),
    input_variables=["question", "scope", "areas"],
)


# function that generates framework suggestions based on the user question, scope, and identified areas
def generate_framework_suggestions_based_on_context(question: str, scope: str, areas: str) -> str:
    _, llm = get_adapters()

    suggested_frameworks = llm.generate(
        _framework_suggestion_prompt.format_prompt(
            question=question,
            scope=scope,
            areas=areas
        )
    ).strip()

    return suggested_frameworks