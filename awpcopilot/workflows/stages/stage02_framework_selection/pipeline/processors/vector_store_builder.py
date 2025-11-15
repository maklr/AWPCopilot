# awpcopilot/workflows/stages/stage02_framework_selection/pipeline/processors/vector_store_builder.py
from typing import Sequence
import uuid
from langchain_chroma import Chroma
from awpcopilot.adapters.factory import get_adapters
from awpcopilot.config import VECTORSTORE_DIR_WITHOUT_EMB_NAME
from awpcopilot.workflows.utils.utils import log_info
from langchain_community.vectorstores.utils import filter_complex_metadata
from langchain.schema import Document as LCDoc
from pathlib import Path
import os

# builds or updates a chroma vector store with the given documents and framework key
def build_store(lc_docs: Sequence[LCDoc], *, database_dir_path: str | Path, framework_key: str) -> Chroma:
    # ensure the target directory exists
    os.makedirs(database_dir_path, exist_ok=True)
    add_framework_to_db_present_list(framework_key, database_dir_path)
    log_info(f"Database at {database_dir_path}")
    
    # sanitize metadata to only include json-serializable fields
    safe_docs = filter_complex_metadata(lc_docs)
    # create unique ids per document using framework key, chunk id, and a uuid4
    doc_ids = [
        f"{framework_key}_{doc.metadata['chunk_id']}_{uuid.uuid4()}"
        for doc in safe_docs
    ]

    # get the embedding model and check whether a chroma db already exists
    embedding_model, _ = get_adapters()
    db_exists = Path(database_dir_path, "chroma.sqlite3").is_file()
    
    if db_exists:
        log_info(f"Datenbank vorhanden, füge nur neue Dokumente hinzu")
        # open existing chroma store to append only new docs
        vectordb = Chroma(
            persist_directory=str(database_dir_path),
            embedding_function=embedding_model
        )
        # collect existing ids to avoid duplicates
        existing_ids = set(vectordb.get()["ids"])
        # pair new ids with docs and keep only non-existing ones
        new_pairs = [
            (did, doc)
            for did, doc in zip(doc_ids, safe_docs)
            if did not in existing_ids
        ]
        if new_pairs:
            # unzip pairs into ids and docs for insertion
            ids_to_add, docs_to_add = zip(*new_pairs)
            vectordb.add_documents(list(docs_to_add), ids=list(ids_to_add))
            log_info(f"{len(ids_to_add)} neue Dokumente hinzugefügt")
        else:
            log_info("Keine neuen Dokumente zum Hinzufügen gefunden")
    else:
        log_info("Keine Datenbank gefunden, erstelle neue")
        # create a new chroma store and persist it with initial documents
        vectordb = Chroma.from_documents(
            safe_docs,
            embedding_model,
            persist_directory=str(database_dir_path),
            ids=doc_ids
        )
        log_info("Datenbank erstellt")
    
    return vectordb


# appends the framework key to a presence list file to track what is loaded in this db path
def add_framework_to_db_present_list(framework_key: str, database_dir_path: Path):
    # ensure directory exists before touching the file
    database_dir_path.mkdir(parents=True, exist_ok=True)

    # create the presence list file if it does not exist
    file_path = database_dir_path / "present_list.txt"
    if not file_path.exists():
        file_path.touch()

    # add the framework key if it is not already recorded
    with file_path.open("a+", encoding="utf-8") as f:
        f.seek(0)
        existing_keys = {line.strip() for line in f if line.strip()}

        if framework_key not in existing_keys:
            log_info(f"Updated {file_path} with key {framework_key}")
            f.write(framework_key + "\n")
        else:
            log_info(f"In file {file_path} key {framework_key} already present")
            
            
# checks whether a chroma database file exists at the default vector store path
def database_present_at_path(path: Path = VECTORSTORE_DIR_WITHOUT_EMB_NAME) -> bool:
    # compute the expected sqlite file path and test for existence
    db_path = path / "chroma.sqlite3"
    return db_path.is_file()