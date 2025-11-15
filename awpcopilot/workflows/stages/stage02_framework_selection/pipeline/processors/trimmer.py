# awpcopilot/workflows/stages/stage02_framework_selection/pipeline/processors/trimmer.py
import re
from awpcopilot.config import CONTENT_BOUNDARIES, DATA_DIR
from awpcopilot.workflows.utils.utils import log_info

# trims the pages of a document to the region between framework-specific start/end markers
def trim_pages(pages: list[dict], framework: str) -> list[dict]:
    log_info(f"Starting trimming process for framework {framework}")

    # load configured content boundaries for the given framework
    bounds = CONTENT_BOUNDARIES.get(framework)
    if not bounds:
        log_info("No boundaries configured. Returning full document.")
        return pages

    # concatenate page texts with form-feed separators for position mapping
    page_texts = ["\n".join(line["text"] for line in p["lines"]) for p in pages]
    full_text = "\f".join(page_texts)
    log_info("Built concatenated text for marker search")
    
    # normalize text to make marker search more robust against spacing/hyphenation
    normalised = _build_normalised(full_text)
    log_info("Normalized text for robust marker matching")
    print_debug_file(framework, normalised, False)
  
    # read the configured start/end marker strings
    start_str = bounds["start"]
    end_str = bounds["end"]

    # locate markers in normalized text (case-insensitive); end search starts after start
    start_idx = normalised.lower().find(start_str.lower()) if start_str else -1
    end_idx = (
        normalised.lower().find(end_str.lower(), start_idx + len(start_str))
        if end_str and start_idx != -1
        else -1
    )

    # flags indicating whether markers were found
    start_found = start_idx != -1
    end_found = end_idx != -1

    log_info(f"Start marker found: {start_found}, End marker found: {end_found}")

    # if no markers are found, return original pages unchanged
    if not start_found and not end_found:
        log_info("No markers found. Returning full document.")
        return pages

    # map character offsets back to page indices
    start_page = char_offset_to_page(start_idx, normalised) if start_found else 0
    end_page = char_offset_to_page(end_idx, normalised) if end_found else len(pages) - 1

    log_info(f"Calculated start page: {start_page}, end page: {end_page}")

    # slice the pages between start and end (inclusive)
    trimmed = pages[start_page : end_page + 1]
    log_info(f"Trimmed document to {len(trimmed)} pages (from {len(pages)})")

    return trimmed


# builds a normalized representation of the document text for reliable marker search
def _build_normalised(text):
    text = text.replace("-\n", "").replace("-\f", "")
    text = text.replace("\f", "<FF>")
    text = re.sub(r"\s+", " ", text)
    return text.replace("<FF>", "\f")


# converts a character offset in the normalized text back to a zero-based page number
def char_offset_to_page(char_pos, normalised):
    sep_positions = [pos for pos, ch in enumerate(normalised) if ch == "\f"]
    return sum(1 for sep in sep_positions if sep < char_pos)


# optionally writes the normalized text to disk to aid debugging
def print_debug_file(framework, normalized, print):
    if print:
        debug_dir = DATA_DIR / "debug"
        debug_dir.mkdir(parents=True, exist_ok=True)
        debug_file = debug_dir / f"normalized_{framework}.txt"
        with open(debug_file, "w", encoding="utf-8") as f:
            f.write(normalized)
        log_info(f"Wrote normalized text to {debug_file}")
