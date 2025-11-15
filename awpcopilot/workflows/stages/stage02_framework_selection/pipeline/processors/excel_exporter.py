# awpcopilot/workflows/stages/stage02_framework_selection/pipeline/processors/excel_exporter.py
import os
import pandas as pd
from awpcopilot.config import EXCEL_PREFIX, EXCEL_EXTENSION
from awpcopilot.workflows.utils.utils import ensure_dir, get_next_filename, log_info

# exports extracted chunks into an excel file for further use or review
def export_chunks_to_excel(chunks, key, upload_dir):
    log_info(f"Started uploading chunks to excel to {upload_dir}")

    # ensure that the upload directory exists
    ensure_dir(upload_dir)
    # compute the next available filename with given prefix and extension
    filename = get_next_filename(directory=upload_dir, prefix=(EXCEL_PREFIX + "_" + key + "_"), extension=EXCEL_EXTENSION)
    path = os.path.join(upload_dir, filename)

    # build a dataframe with only the relevant fields
    df = pd.DataFrame(chunks)
    df = df[["id", "title", "text", "source", "page_start", "page_end"]]
    df.columns = ["ID", "Title", "Text", "Source", "Page Start", "Page End"]

    # write the dataframe to excel
    df.to_excel(path, index=False)
    log_info(f"Wrote chunks to excel at path {path}")