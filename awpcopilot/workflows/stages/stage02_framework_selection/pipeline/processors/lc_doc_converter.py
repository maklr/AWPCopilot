# awpcopilot/workflows/stages/stage02_framework_selection/pipeline/processors/lc_doc_converter.py
from typing import List, Sequence
from langchain.schema import Document as LCDoc

# converts extracted chunks into langchain Document objects with metadata
def to_lc_docs(chunks: Sequence[dict], *, source_name: str, framework_key: str) -> List[LCDoc]:
    docs: List[LCDoc] = []
    for c in chunks:
        docs.append(
            LCDoc(
                page_content=c["text"],
                metadata={
                    "chunk_id": c["id"],
                    "source": c.get("source", source_name),
                    "framework": framework_key, 
                    "hier_path": c.get("title"),
                    "page_start": c.get("page_start"),
                    "page_end": c.get("page_end"),
                    "reference": c.get("reference"),
                },
            )
        )
    return docs