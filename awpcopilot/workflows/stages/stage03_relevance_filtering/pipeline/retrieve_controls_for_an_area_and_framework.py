# awpcopilot/workflows/stages/stage03_relevance_filtering/pipeline/retrieve_controls_for_an_area_and_framework.py
import hashlib
from pathlib import Path
from typing import List, Dict, Tuple
from langchain_chroma import Chroma
from langchain_core.documents import Document
import pandas as pd
from awpcopilot.workflows.stages.stage03_relevance_filtering.pipeline.generate_synthetic_area_from_area import generate_synthetic_area_from_area
from awpcopilot.workflows.stages.stage03_relevance_filtering.pipeline.generate_synonyms_for_control_area_search import generate_keywords_with_synonyms
from awpcopilot.workflows.stages.stage03_relevance_filtering.pipeline.search_db_with_similarity import search_db_docs_with_similarity
from awpcopilot.workflows.stages.stage03_relevance_filtering.pipeline.search_db_with_keywords import search_db_docs_with_keywords
from awpcopilot.workflows.utils.opening_db import open_db
from awpcopilot.workflows.utils.utils import log_info, setup_logging

# returns a stable hash key for a document based on its page content
def _doc_key(doc: Document) -> str:
    return hashlib.sha256(doc.page_content.encode("utf-8")).hexdigest()

# distance multiplier that defines how far from the best hit we still accept results
SIMILARITY_THRESHOLD = 1.2 # allow +20 % distance


# performs a hybrid retrieval (semantic similarity + keyword search) and merges results by best distance
def hybrid_search_controls_for_area_and_framework(
    area: str, 
    framework_key:str, 
    k_similarity: int = 15, 
    keyword_penalty: float = 1.5, 
    *, 
    return_scores: bool = False,
) -> List[Document]:
    log_info(f"Starting hybrid search with similarity of {k_similarity} controls and keyword boosting of {keyword_penalty}")
   
    database = open_db()

    log_info(f"Generating synthetic expansion of area statement {area}")
    synthetic_area = generate_synthetic_area_from_area(area)
    
    log_info(f"Searching DB with similarity")
    similarity_docs = search_db_docs_with_similarity(database, synthetic_area, framework_key, k_similarity)
    log_info(f"Retrieved {len(similarity_docs)} many documents with similarity")

    log_info(f"Searching DB with keywords")
    keywords = generate_keywords_with_synonyms(area)
    keyword_docs = search_db_docs_with_keywords(database, keyword_penalty, keywords, framework_key)
    log_info(f"Retrieved {len(keyword_docs)} many documents with keywords")

    # dictionary keyed by document hash to keep the best (lowest) distance per chunk
    score_dict: Dict[str, Tuple[Document, float]] = {}

    # add similarity hits
    for doc, dist in similarity_docs:
        score_dict[_doc_key(doc)] = (doc, dist)

    # merge keyword hits by taking the minimum distance when duplicates occur
    for doc, dist in keyword_docs:
        key = _doc_key(doc)
        cur_doc, cur_dist = score_dict.get(key, (doc, float("inf")))
        if dist < cur_dist:
            score_dict[key] = (doc, dist)

    # order combined results by ascending distance (best first)
    merged = sorted(score_dict.values(), key=lambda t: t[1])

    if not merged:
        return []
    
    # keep only results within a fraction of the best score (pre-filter guardrail)
    top_score = merged[0][1]
    results: List[Tuple[Document, float]] = [
        (d, s) for d, s in merged if s >= top_score * 0.6
    ]

    # apply absolute threshold relative to the best distance
    best_dist = merged[0][1]
    threshold = best_dist * SIMILARITY_THRESHOLD
    log_info(f"Setting similarity threshold to keep {SIMILARITY_THRESHOLD} times the best one which results in a threshold of {threshold}")

    results = [(d, dist) for d, dist in merged if dist <= threshold]

    log_info(f"Returning {len(results)} controls")
    if return_scores:
        return results
    return [d for d, _ in results]


# simple local test harness that writes the top retrieval results to markdown
if __name__ == "__main__":
    setup_logging()

    area = "Change Management"
    framework = "nist"

    # get (Document, distance) pairs
    hits: List[Tuple[Document, float]] = hybrid_search_controls_for_area_and_framework(
        area,
        framework,
        return_scores=True,
    )
    log_info(f"Received {len(hits)} docs")

    # keep the 7 best (lowest distance)
    top_hits = sorted(hits, key=lambda t: t[1])[:7]

    records = []
    for rank, (doc, dist) in enumerate(top_hits, 1):
        records.append(
            {
                "rank": rank,
                "distance": round(dist, 4),
                "page_content": doc.page_content,
                "meta_hier_path": doc.metadata.get("hier_path"),
                "meta_chunk_id": doc.metadata.get("chunk_id"),
                "meta_page_start": doc.metadata.get("page_start"),
                "meta_framework": doc.metadata.get("framework"),
            }
        )

    df = pd.DataFrame(records)

    out = Path("retrieval_results_nist.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(df.to_markdown(index=False), encoding="utf-8")

    log_info(f"Markdown saved to: {out.resolve()}")