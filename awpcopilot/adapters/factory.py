# awpcopilot/adapters/factory.py
import os
from typing import Tuple, Dict, Type
from awpcopilot.adapters.local_ollama import OllamaEmbedAdapter, OllamaLLMAdapter, OllamaPhiAdapter, installed_ollama_base_names
from awpcopilot.adapters.openai import OpenAIChat4oAdapter, OpenAIEmbedAdapter, OpenAIChatAdapter
from awpcopilot.adapters.base import AbstractEmbeddings, AbstractLLM
from awpcopilot.workflows.utils.utils import log_info

# registry mapping human-friendly names to llm adapter classes
LLM_ADAPTERS: dict[str, type[AbstractLLM]] = {
    "OpenAI ChatGPT-4o-mini": OpenAIChatAdapter,
    "OpenAI ChatGPT-4o": OpenAIChat4oAdapter,
    "Ollama (local) Llama-3": OllamaLLMAdapter,
    "Ollama (local) Phi-3": OllamaPhiAdapter,
}

# cached singleton instances for embedding and llm adapters
_CURRENT_EMB:    AbstractEmbeddings = None
_CURRENT_LLM:    AbstractLLM        = None

# return current embedding and llm adapters, creating them based on env if needed
def get_adapters() -> tuple[AbstractEmbeddings, AbstractLLM]:
    global _CURRENT_EMB, _CURRENT_LLM
    if _CURRENT_EMB is None or _CURRENT_LLM is None:
        backend = os.getenv("AI_BACKEND", "ollama").lower()
        if backend == "openai":
            emb, llm = OpenAIEmbedAdapter(), OpenAIChatAdapter()
        elif backend == "ollama":
            emb, llm = OllamaEmbedAdapter(), OllamaLLMAdapter()
        else:
            raise ValueError(f"Unknown AI_BACKEND={backend!r}")
        _CURRENT_EMB, _CURRENT_LLM = emb, llm
    return _CURRENT_EMB, _CURRENT_LLM

# instantiate all known llm adapters to list available choices with their defaults
def list_llm_adapters() -> dict[str, AbstractLLM]:
    return {name: cls() for name, cls in LLM_ADAPTERS.items()}

# probe whether each llm option is usable in the current environment
def llm_availability() -> dict[str, bool]:
    installed = set(installed_ollama_base_names())
    result: dict[str, bool] = {}
    for name, cls in LLM_ADAPTERS.items():
        adapter = cls()
        provider = getattr(adapter, "PROVIDER", "")
        if provider == "ollama":
            base = adapter.model_name.split(":")[0]
            result[name] = base in installed
        else:
            result[name] = True
    return result

# set the active global llm by its display name with sanity checks
def set_current_llm(display_name: str) -> None:
    log_info(f"setting current llm to: {display_name}")
    if display_name not in LLM_ADAPTERS:
        log_info(f"No such LLM adapter: {display_name!r}")
        raise KeyError(f"No such LLM adapter: {display_name!r}")

    cls = LLM_ADAPTERS[display_name]

    probe = cls()
    provider = getattr(probe, "PROVIDER", "")

    if provider == "ollama":
        base = probe.model_name.split(":")[0]
        installed = set(installed_ollama_base_names())
        if base not in installed:
            log_info(f"Ollama model {probe.model_name!r} is not installed locally.")
            raise ValueError(
                f"Ollama model {probe.model_name!r} is not installed locally."
            )

    log_info(f"setting global llm to  {display_name}")
    global _CURRENT_LLM
    _CURRENT_LLM = probe
    log_info(f"_CURRENT_LLM is set to {_CURRENT_LLM}")

# get the active global llm instance, initializing defaults if necessary
def get_current_llm() -> AbstractLLM:
    if _CURRENT_LLM is None:
        log_info("_CURRENT_LLM is none")
        get_adapters()
    return _CURRENT_LLM