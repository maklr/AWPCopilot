# awpcopilot/awpcopilot_launcher.py
from pathlib import Path
import sys, os
from PySide6.QtWidgets import QApplication
from awpcopilot.gui.windows.chat_window import ChatWindow 
from awpcopilot.config import BASE_DIR, PROJECT_ROOT, settings
from dotenv import load_dotenv
from awpcopilot.workflows.utils.utils import setup_logging, log_info
import awpcopilot.workflows.stages.stage01_scope_definition.answer  # noqa: F401
import awpcopilot.workflows.stages.stage02_framework_selection.answer  # noqa: F401
import awpcopilot.workflows.stages.stage03_relevance_filtering.answer  # noqa: F401
import awpcopilot.workflows.stages.stage04_workstep_development.answer  # noqa: F401
import tiktoken_ext.openai_public
from awpcopilot.adapters.factory import llm_availability

# load environment variables from the project-level .env file
load_dotenv(BASE_DIR.parent / ".env")
os.environ["CHROMA_TELEMETRY_ENABLED"] = "False"

def run() -> None:
    # configure logging sinks/format early so all messages are captured
    setup_logging()
    # log the resolved project root for easier diagnostics
    log_info(f"PROJECT_ROOT = {PROJECT_ROOT}")
    # log which llm backends are available in the current environment
    log_info(f"LLM availability: {llm_availability()}")
    # mark the start of the application in the logs
    log_info("AWP starting ...")
    # create the qt application object using current process args
    app = QApplication(sys.argv)
    # instantiate the main chat window
    win = ChatWindow()
    # make the window visible and bring it to the front
    win.show()
    win.raise_()
    win.activateWindow()
    # confirm that the gui has been created successfully
    log_info("Load GUI Window")
    # enter the qt event loop and block until the app exits
    app.exec()

if __name__ == "__main__":
    run()