# awpcopilot/gui/answer_worker.py
from PySide6.QtCore import QObject, QRunnable, Signal
from awpcopilot.workflows.query import answer

# worker that runs the llm query in a background thread
class AnswerWorker(QObject, QRunnable):
    # emitted when the worker finishes with the response text
    finished = Signal(str)

    def __init__(self, question: str, mode: str | None):
        # initialize QObject and QRunnable base classes
        QObject.__init__(self)
        QRunnable.__init__(self)
        self.question = question
        self.mode     = mode
        # auto delete this runnable when done
        self.setAutoDelete(True)

    # run is executed in the thread pool
    def run(self):
        try:
            # call the query function with question and mode
            resp = answer(self.question, self.mode)
        except Exception as exc:
            # catch errors and format them as response
            resp = f"Error: {exc}"
        # emit finished signal with response text
        self.finished.emit(resp)