import pkgutil
import importlib
from typing import Callable
from langchain_core.output_parsers import PydanticOutputParser
from awpcopilot.adapters.factory import get_adapters
from awpcopilot.workflows.utils.detect_lan import set_session_language_by_text
from awpcopilot.workflows.utils.states import session_state
from awpcopilot.config import STAGES_DIR

# map stage keys to their prompt module path and corresponding session_state attribute
_STAGE_MODULES: dict[str, tuple[str, str]] = {}

# dynamically discover all stage prompt modules under STAGES_DIR
for finder, pkg_name, ispkg in pkgutil.iter_modules([STAGES_DIR]):
    if not ispkg:
        continue
    prompt_path = f"awpcopilot.workflows.stages.{pkg_name}.prompt"
    prompt_mod = importlib.import_module(prompt_path)
    key = getattr(prompt_mod, "STAGE_KEY", None)
    state_attr = getattr(prompt_mod, "STATE_ATTR", None)
    if key and state_attr:
        _STAGE_MODULES[key] = (prompt_path, state_attr)

# get function that builds prompt for a stage (supports both generic and custom-named builders)
def _get_build_fn(mod) -> Callable:
    stage_snake = mod.STAGE_KEY.lower().replace(" ", "_")
    fn_name = f"build_{stage_snake}_prompt"
    return getattr(mod, fn_name, mod.build_prompt)

# handle a user question for a given stage key
def answer_stage(question: str, stage_key: str) -> str:
    # update session language by analyzing question
    set_session_language_by_text(question)

    # ensure stage is valid
    if stage_key not in _STAGE_MODULES:
        raise ValueError(f"Unknown stage: {stage_key}")

    # import prompt builder for the stage
    module_path, state_attr = _STAGE_MODULES[stage_key]
    mod = importlib.import_module(module_path)
    build_fn = _get_build_fn(mod)

    # build prompt and memory object
    prompt_tpl, memory = build_fn(question)
    _, llm = get_adapters()

    # generate answer with llm and update memory
    visible_answer = llm.generate(prompt_tpl.format()).strip()
    memory.add("user", question)
    memory.add("assistant", visible_answer)

    # try to parse structured data into session_state if possible
    model_cls = type(getattr(session_state, state_attr))
    if hasattr(model_cls, "missing_fields"):
        parser = PydanticOutputParser(pydantic_object=model_cls)
        extract_prompt = (
            f"{parser.get_format_instructions()}\n"
            f"Conversation tail:\nAuditor: {question}\nAWPCopilot: {visible_answer}\nJSON:"
        )
        try:
            extracted = parser.parse(llm.generate(extract_prompt).strip())
            setattr(session_state, state_attr, extracted)
            if not extracted.missing_fields():
                visible_answer += (
                    "\n\nGreat, this stage is complete. You can switch to the next button whenever you're ready."
                )
        except Exception:
            # ignore parsing errors and continue with visible answer
            pass

    return visible_answer