from awpcopilot.workflows.utils.utils import log_info
from typing import List, Tuple
from langchain_core.documents import Document

# searches the vector database for documents similar to a query string
def search_db_docs_with_similarity(
    vector_db, 
    query: str, 
    framework_key: str, 
    k_similarity: int
) -> List[Tuple[Document, float]]:
    # restrict search to documents of the selected framework
    filter_dict = {"framework": {"$eq": framework_key}} if framework_key else None
    log_info(f"starting searching db wit similarity with filter_dict={filter_dict}")
    # perform similarity search and return (document, distance) pairs
    return vector_db.similarity_search_with_score(query, k=k_similarity, filter=filter_dict)