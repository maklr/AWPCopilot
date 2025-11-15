# awpcopilot/core/ingest/run_pipeline.py
import os
import logging
from pathlib import Path
from awpcopilot.adapters.factory import get_adapters
from awpcopilot.config import FRAMEWORK_DIR, VECTORSTORE_DIR_WITHOUT_EMB_NAME, IMPLEMENTED_FRAMEWORKS, is_supported_pdf
from awpcopilot.workflows.stages.stage02_framework_selection.pipeline.processors.trimmer import trim_pages
from awpcopilot.workflows.utils.utils import log_info, setup_logging, ensure_dir
from awpcopilot.workflows.stages.stage02_framework_selection.pipeline.processors.pdf_reader import ingest_pdf
from awpcopilot.workflows.stages.stage02_framework_selection.pipeline.processors.heading_detector import detect_headings
from awpcopilot.workflows.stages.stage02_framework_selection.pipeline.processors.chunker import chunk_document
from awpcopilot.workflows.stages.stage02_framework_selection.pipeline.processors.cleaner import clean_pages
from awpcopilot.workflows.stages.stage02_framework_selection.pipeline.processors.vector_store_builder import build_store
from awpcopilot.workflows.stages.stage02_framework_selection.pipeline.processors.lc_doc_converter import to_lc_docs


# function that runs the pipeline to convert a pdf into a vector database
def pipeline_runner_pdf_to_vector_db(file_path: Path):
    # get the embedding model and prepare the database path
    embedding_model, _ = get_adapters()
    database_path = VECTORSTORE_DIR_WITHOUT_EMB_NAME / embedding_model.model_name
    log_info(f"Pipeline to ingest {file_path} into Database {database_path} started")
    
    log_info("Check if framework is supported")
    # check if the given pdf matches a supported framework
    key = is_supported_pdf(file_path)
    if key is None:
        return

    log_info(f"Converting file of {key} to pages")
    # convert pdf into individual pages
    pages = ingest_pdf(str(file_path)) 
    log_info(f"Extracted {len(pages)} pages out of {key}")
    
    # trim unnecessary content from pages based on framework
    pages = trim_pages(pages, framework=key)
    log_info(f"Trimmed pages count: {len(pages)}")
    
    log_info("Clean extracted pages...")
    # clean extracted pages to remove artifacts and return normalized content
    pages, _ = clean_pages(pages, verbose=False) 
    
    log_info("Searching cleaned pages for headings")
    # detect headings inside cleaned pages
    headings = detect_headings(pages, framework=key)
    log_info(f"Found {len(headings)} headings in cleaned pages")

    log_info(f"Start chunking framework {key} with source file {file_path.name} {len(pages)} pages and {len(headings)} headings")
    # split the pages into smaller chunks of text based on headings
    chunks = chunk_document(pages, headings, source=file_path.name, framework=key)
    if not chunks:
        log_info(f"No chunks for framework {key}, abort")
        return
    log_info(f"Extracted {len(chunks)} chunks")
    
    log_info(f"Converting chunks to langchain documents with {file_path.name} and key = {key}")
    # convert chunks into langchain documents for later vectorization
    lc_docs = to_lc_docs(chunks, source_name=file_path.name, framework_key=key)
    
    log_info(f"Uploading langchain documents to database at {database_path}")
    # build and store the vector database from langchain documents
    build_store(lc_docs, database_dir_path=database_path, framework_key=key)
        

if __name__ == "__main__":
    setup_logging()
    log_info("started file to db upload pipeline by hand")
    pipeline_runner_pdf_to_vector_db()