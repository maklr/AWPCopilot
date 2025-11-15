# awpcopilot/workflows/stages/stage03_relevance_filtering/pipeline/generate_synonyms_for_control_area_search.py
from typing import List
from langchain.prompts import FewShotPromptTemplate, PromptTemplate
from awpcopilot.adapters.factory import get_adapters
from awpcopilot.workflows.utils.utils import log_info

# few-shot seed examples mapping areas to representative keyword lists
_SYNONYMS_FEWSHOT = [
    {
        "area": "Change Management",
        "keywords": "change, release, patch, version control, change control",
    },
    {
        "area": "Supplier Management",
        "keywords": "supplier, vendor, third party, outsourcing, vendor, contract",
    },
    {
        "area": "Monitoring Activities",
        "keywords": "monitoring, log review, event analysis, alerting, continuous control, detection",
    },
    {
        "area": "Physical Security",
        "keywords": "physical, physical access, badge, perimeter, facility, guard, CCTV",
    },
    {
        "area": "Penetration Testing",
        "keywords": "penetration, pentest, red teaming, TLPT",
    },
]

# prompt template that instructs the llm to emit comma-separated keywords for a given area
_BASE_PROMPT = FewShotPromptTemplate(
    examples=_SYNONYMS_FEWSHOT,
    example_prompt=PromptTemplate(
        input_variables=["area", "keywords"],
        template="Area: {area}\n"
                 "Keywords: {keywords}",
    ),
    prefix=(
        "You are a IT and cybersecurity domain expert.\n"
        "You are part of a retrieval pipeline and should provide words for "
        "keyword search in standards, frameworks and laws. Given"
        "an internal audit area, list up to {n} concise keywords or synonyms. "
        "Separate them with commas and do not add extra commentary."
    ),
    suffix="Area: {area}\nKeywords:",
    input_variables=["area", "n"],
)

# generates up to n keywords/synonyms for the provided area using the llm
def generate_keywords_with_synonyms(text: str, max_terms: int = 8) -> List[str]:
    log_info(f"Generating up to {max_terms} keyword synonyms for '{text}'")

    _, llm = get_adapters()
    prompt = _BASE_PROMPT.format_prompt(area=text, n=max_terms)
    raw = llm.generate(prompt).strip()
    log_info(f"LLM returned keywords: \"{raw}\"")

    # split the llm output by commas, normalize whitespace, and cap at max_terms
    keywords = [k.strip() for k in raw.split(",") if k.strip()]
    return keywords[:max_terms]


# simple manual test harness to preview keyword generation for sample areas
if __name__ == "__main__":
    areas = [
        "Third Party Risk",
        "Network Segregation",
        "Contract Management",
        "Physical Security",
        "Incident Response",
    ]
    for a in areas:
        print(a, "→", generate_keywords_with_synonyms(a, max_terms=6))