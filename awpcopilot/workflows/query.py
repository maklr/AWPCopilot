from typing import Optional
import pkgutil
import importlib
from awpcopilot.config import STAGES_DIR
from awpcopilot.workflows.answer_stage import answer_stage

# dynamic registry of stage-specific answer strategies
ANSWER_STRATEGIES: dict[Optional[str], callable] = {}

# discover all stage packages in STAGES_DIR and import their answer modules
for finder, pkg_name, ispkg in pkgutil.iter_modules([STAGES_DIR]):
    if not ispkg:
        continue
    module_path = f"awpcopilot.workflows.stages.{pkg_name}.answer"
    mod = importlib.import_module(module_path)
    key = getattr(mod, "STAGE_KEY", None)
    if key:
        ANSWER_STRATEGIES[key] = mod.answer

# delegate a question to the correct stage-specific answer function
def answer(question: str, mode: Optional[str] = None) -> str:
    fn = ANSWER_STRATEGIES.get(mode) or ANSWER_STRATEGIES[None]
    return fn(question)

# quick test when running this file directly
if __name__ == "__main__":
    print(answer("Was ist der aktuelle LLM-Adapter?"))