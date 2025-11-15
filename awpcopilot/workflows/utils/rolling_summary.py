# awpcopilot/core/memory/rolling_summary.py
from typing import List, Tuple
from awpcopilot.adapters.factory import get_adapters

# rolling memory that keeps a short buffer and collapses older turns into a summary
class RollingSummaryMemory:
    # create a memory with buffer size k and empty state
    def __init__(self, k: int = 6) -> None:
        # number of recent turns to keep verbatim before summarizing
        self.k = k
        # ring buffer of (role, content) pairs kept verbatim
        self.buffer: List[Tuple[str, str]] = []
        # accumulated long-term summary in free text
        self.summary: str = ""

    # summarize a chunk of turns using the current llm
    def _summarize_chunk(self, chunk: List[Tuple[str, str]]) -> str:
        _, llm = get_adapters()
        joined = "\n".join(f"{r.upper()}: {c}" for r, c in chunk)
        prompt = (
            "Fasse die folgende Unterhaltung ultra-kurz zusammen (max 2 Sätze, deutsch):\n\n"
            f"{joined}\n\nZUSAMMENFASSUNG:"
        )
        return llm.generate(prompt).strip()

    # add a turn and, if the buffer is too long, fold half of it into the summary
    def add(self, role: str, content: str) -> None:
        # escape braces so prompt templating does not break later
        safe_content = content.replace("{", "{{").replace("}", "}}")
        self.buffer.append((role, safe_content))
        if len(self.buffer) > self.k:
            # split buffer in half: summarize older half, keep newer half
            cut = len(self.buffer) // 2
            chunk, self.buffer = self.buffer[:cut], self.buffer[cut:]
            new_summary = self._summarize_chunk(chunk)
            # merge new summary with existing one and re-summarize to keep it compact
            merged = f"{self.summary} {new_summary}".strip()
            self.summary = self._summarize_chunk([("system", merged)])

    # build a message list (system summary first, then recent buffer) for prompts
    def build_messages(self) -> list[tuple[str, str]]:
        msgs: list[tuple[str, str]] = []
        if self.summary:
            # expose long-term memory as a low-priority system hint
            msgs.append((
                "system",
                f"LANGZEIT-ERINNERUNG (niedrige Priorität): {self.summary}"
            ))
        msgs.extend(self.buffer)
        return msgs