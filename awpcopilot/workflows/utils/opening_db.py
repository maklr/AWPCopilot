from langchain_chroma import Chroma
from awpcopilot.adapters.factory import get_adapters
from awpcopilot.config import VECTORSTORE_DIR_WITHOUT_EMB_NAME
from awpcopilot.workflows.utils.utils import log_info

# open a chroma vector database for the current embedding model
def open_db() -> Chroma:
    # get current embedding and llm adapters
    embedding_model, _ = get_adapters()
    
    # construct database path based on embedding model name
    db_path = VECTORSTORE_DIR_WITHOUT_EMB_NAME / embedding_model.model_name
    
    # check if database file exists
    if not (db_path / "chroma.sqlite3").is_file():
        log_info(f"No DB present at {db_path}/chroma.sqlite3")
        return None
    
    # log and open chroma database
    log_info(f"Opening Database at {db_path!s} with model {embedding_model.model_name}")
    database = Chroma(persist_directory=str(db_path), embedding_function=embedding_model)
    return database