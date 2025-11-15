from awpcopilot.workflows.utils.utils import log_info

# searches the vector database using plain keywords and applies a penalty to distances
def search_db_docs_with_keywords(
    vector_db,
    keyword_penalty: float,
    keywords: list[str],
    framework_key: str,
    k_per_kw: int = 5,
):
    # restrict search to documents of the selected framework
    filter_dict = {"framework": {"$eq": framework_key}} if framework_key else None
    log_info(f"starting searching db wit keywords with filter_dict={filter_dict}")
    out = []
    # run similarity search for each keyword separately and apply penalty to retrieved scores
    for kw in keywords:
        for doc, dist in vector_db.similarity_search_with_score(kw, k=k_per_kw, filter=filter_dict):
            out.append((doc, dist * keyword_penalty))
    return out