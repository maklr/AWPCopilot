# awpcopilot/prompts/prompt_stage.py
from typing import Dict, Tuple, List
from langchain_core.prompts import ChatPromptTemplate
from awpcopilot.workflows.utils.detect_lan import language_hint
from awpcopilot.workflows.utils.rolling_summary import RollingSummaryMemory

# default system header used for all prompts
SYSTEM_HEADER = (
    "You are an Chatbot called 'AWPCopilot' to support internal auditors. "
    "Auditor = pilot, you = copilot. "
    "Reply in the user's language, "
    "ask clarifying questions only when essential."
)

# stage-specific rolling memories
_STAGE_MEMORIES: Dict[str, RollingSummaryMemory] = {}

# get memory object for a stage, create if missing
def get_memory(stage_key: str) -> RollingSummaryMemory:
    if stage_key not in _STAGE_MEMORIES:
        _STAGE_MEMORIES[stage_key] = RollingSummaryMemory(k=6)
    return _STAGE_MEMORIES[stage_key]

# build a chat prompt with memory, system header, reference data, and language hint
def build_prompt(
    stage_key: str,
    system_header: str,
    question: str,
    retrieval_block: str = ""
) -> Tuple[ChatPromptTemplate, RollingSummaryMemory]:
    mem = get_memory(stage_key)

    # start with system header
    messages: List[Tuple[str, str]] = [("system", system_header)]

    # add retrieval context if available
    if retrieval_block:
        messages.append(("system", f"Relevant reference data:\n{retrieval_block}"))

    # append conversation memory
    messages.extend(mem.build_messages())

    # add current user question
    messages.append(("user", question))

    # append language hint for consistent response language
    messages.append(("system", language_hint(question)))

    return ChatPromptTemplate.from_messages(messages), mem