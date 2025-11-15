# awpcopilot/workflows/stages/stage03_relevance_filtering/pipeline/retrieve_controls_for_all_frameworks.py
from typing import Dict, List
from langchain_core.documents import Document
from awpcopilot.workflows.stages.stage03_relevance_filtering.pipeline.retrieve_controls_for_an_area_and_framework import hybrid_search_controls_for_area_and_framework
from awpcopilot.config import VECTORSTORE_DIR_WITHOUT_EMB_NAME
from awpcopilot.adapters.factory import get_adapters
from awpcopilot.state import get_selected_framework


# retrieves relevant controls for the given area from all currently selected frameworks
def controls_for_area_all_frameworks(area: str, *, k_similarity: int = 15) -> Dict[str, List[Document]]:
    results: Dict[str, List[Document]] = {}
    for framework_key in get_selected_framework():
        hits = hybrid_search_controls_for_area_and_framework(
            area,
            framework_key=framework_key,
            k_similarity=k_similarity,
        )
        results[framework_key] = hits
    return results


# returns the list of framework keys that are marked as present in the vectorstore db
def get_framework_keys_present_in_db() -> List[str]:
    embedding_model, _ = get_adapters()
    list_file = VECTORSTORE_DIR_WITHOUT_EMB_NAME / embedding_model.model_name / "present_list.txt"
    if not list_file.is_file():
        raise FileNotFoundError(f"{list_file} nicht gefunden")
    with list_file.open("r", encoding="utf-8") as f:
        keys = [ln.strip() for ln in f if ln.strip()]
    return keys