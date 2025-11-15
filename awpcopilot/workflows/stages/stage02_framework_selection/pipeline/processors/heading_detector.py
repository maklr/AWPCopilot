# awpcopilot/workflows/stages/stage02_framework_selection/pipeline/processors/heading_detector.py
import re
from awpcopilot.config import HEADING_PATTERNS

# detects headings in pdf pages based on framework-specific regex patterns
def detect_headings(pages, framework: str):
    if framework not in HEADING_PATTERNS:
        raise ValueError(f"No patterns for framework '{framework}' in config.")

    # compile regex patterns for the given framework
    patterns = HEADING_PATTERNS[framework]
    compiled = []
    for entry in patterns:
        if isinstance(entry, tuple) and len(entry) == 2:
            pat, level = entry
        else:
            pat, level = entry, framework
        compiled.append((re.compile(pat), level))

    # scan through pages and collect headings that match patterns
    headings = []
    for page in pages:
        fs_list = [ln["fontsize"] for ln in page["lines"]]
        avg_fs = sum(fs_list) / len(fs_list) if fs_list else 0

        for idx, ln in enumerate(page["lines"]):
            text = ln["text"]
            fs = ln["fontsize"]

            for rx, level in compiled:
                if rx.match(text):
                    headings.append({
                        "page":      page["page_num"],
                        "line_idx":  idx,
                        "text":      text.strip(),
                        "fontsize":  fs,
                        "level":     level
                    })
                    break

    return headings