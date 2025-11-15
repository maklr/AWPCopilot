# awpcopilot/core/readers/file_reader.py
from pathlib import Path
import shutil

from PySide6.QtWidgets import QWidget, QFileDialog, QMessageBox, QDialog
from awpcopilot.config import UPLOAD_DIR as _UPLOAD_DIR, ACCEPTED_FRAMEWORKS
from awpcopilot.gui.components.popup import PopupDialog, ConfirmDialog
from awpcopilot.workflows.stages.stage02_framework_selection.pipeline.pipeline_runner_pdf_to_vector_db import pipeline_runner_pdf_to_vector_db
from awpcopilot.workflows.utils.detect_lan import get_session_language
from awpcopilot.workflows.utils.utils import log_info

# file type filters for open dialog
_FILTERS = (
    "Dokumente (*.pdf *.docx *.xlsx *.pptx *.md *.markdown *.adoc *.asciidoc *.html *.xhtml *.csv);;"
    "Bilder (*.png *.jpeg *.jpg *.tiff *.bmp *.webp)"
)

# show a simple popup dialog with a message
def show_popup(parent: QWidget, message: str) -> None:
    dlg = PopupDialog(message, parent)
    dlg.exec()

# handle user selecting and uploading a file into the system
def handle_user_file_upload(parent: QWidget) -> None:
    log_info("Open file upload interface...")
    lang = get_session_language()

    # open file selection dialog
    file_path, _ = QFileDialog.getOpenFileName(
        parent,
        "Datei hochladen" if lang == "de" else "File upload",
        str(Path.home()),
        _FILTERS
    )
    if not file_path:
        log_info("No file provided")
        return

    file_name = Path(file_path).stem
    matched_name = None
    log_info(f"Check if {file_name} a implemented framework")
    for name, pattern in ACCEPTED_FRAMEWORKS:
        if pattern.search(file_name):
            matched_name = name
            break
    
    # unsupported framework: show popup and abort
    if not matched_name:
        log_info(f"Framework {file_name} is not supported, abort")
        msg = (
            f"Framework für Datei {file_name} nicht unterstützt."
            if lang == "de"
            else f"Framework for file {file_name} is not supported."
        )
        dlg = PopupDialog(msg, ok_text="OK", parent=parent)
        dlg.exec()
        return
    
    
    log_info(f"Asking user if {file_name} should be uploaded into DB")

    if lang == "de":
        msg = (
            f"Datei {file_name} erkannt als {matched_name}.\n"
            "Soll die Datei jetzt verarbeitet und in die Datenbank geladen werden? "
            "Das kann einige Sekunden dauern."
        )
        ok_text, cancel_text = "OK", "Abbrechen"
    else:
        msg = (
            f"File {file_name} recognized as {matched_name}.\n"
            "Do you want to process it now and load into the database? "
            "This may take a few seconds."
        )
        ok_text, cancel_text = "OK", "Cancel"

    dlg = ConfirmDialog(msg, confirm_text=ok_text, cancel_text=cancel_text, parent=parent)
    if dlg.exec() != QDialog.Accepted:
        log_info(f"User stopped upload of {file_name}")
        return

    # copy file into upload dir
    _UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    dest = _UPLOAD_DIR / Path(file_path).name
    log_info(f"Coping {file_name} to {dest} ")
    shutil.copy2(file_path, dest)
    
    # trigger pipeline to process pdf and populate vector database
    log_info(f"Starting DB upload of {file_name} to {_UPLOAD_DIR} ")
    pipeline_runner_pdf_to_vector_db(Path(file_path))