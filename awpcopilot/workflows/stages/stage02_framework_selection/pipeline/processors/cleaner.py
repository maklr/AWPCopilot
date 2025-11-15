# awpcopilot/workflows/stages/stage02_framework_selection/pipeline/processors/cleaner.py
from __future__ import annotations
import re
from collections import Counter
from typing import Dict, List, Tuple

# number of lines considered at top and bottom of each page as header/footer candidates
TOP_N = 2
BOT_N = 2

# regex that validates roman numerals (used for detecting roman page numbers)
_ROMAN_RE = re.compile(
    r"^(?=[MDCLXVI])M{0,4}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$",
    re.IGNORECASE,
)
# mapping of roman numeral characters to integer values
_roman_values = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


# converts a roman numeral string to its integer value
def _roman_to_int(s: str) -> int:
    s = s.upper()
    total = 0
    prev = 0
    for ch in reversed(s):
        val = _roman_values[ch]
        total = total - val if val < prev else total + val
        prev = val
    return total


# converts an integer to an uppercase roman numeral string
def _int_to_roman(num: int) -> str:
    vals = [
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"),
        (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"),
        (4, "IV"), (1, "I"),
    ]
    out = []
    for v, sym in vals:
        while num >= v:
            out.append(sym)
            num -= v
    return "".join(out)


# token patterns for decimal and roman page numbers (1–3 digits; i..vii etc.)
_DIGIT_TOKEN = re.compile(r"\b\d{1,3}\b")
_ROMAN_TOKEN = re.compile(r"\b[IVXLCDM]{1,7}\b", re.IGNORECASE)


# scans top/bottom lines of each page to estimate most common numeric offsets for page numbers
def _collect_token_diffs(pages: List[Dict]) -> Tuple[Counter[int], Counter[int]]:
    digit_diff, roman_diff = Counter(), Counter()
    for idx, page in enumerate(pages, start=1):
        candidate_lines = [l["text"] for l in page["lines"][:TOP_N]] + [
            l["text"] for l in page["lines"][-BOT_N:]
        ]
        for text in candidate_lines:
            for m in _DIGIT_TOKEN.finditer(text):
                digit_diff[int(m.group()) - idx] += 1
            for m in _ROMAN_TOKEN.finditer(text):
                tok = m.group()
                if _ROMAN_RE.match(tok):
                    roman_diff[_roman_to_int(tok) - idx] += 1
    return digit_diff, roman_diff


# filters offsets that appear frequently enough to be considered valid
def _valid_offsets(counter: Counter[int], n_pages: int, thr: float = 0.4) -> List[int]:
    min_hits = round(n_pages * thr)
    return [d for d, c in counter.items() if c >= min_hits]


# removes page number tokens (decimal or roman) from a given text line using detected offsets
def _strip_page_nums(text: str, page_no: int, off_dec: List[int], off_rom: List[int]) -> Tuple[str, List[str]]:
    removed = []
    for diff in off_dec:
        n = page_no + diff
        if n < 0:
            continue
        pat = re.compile(rf"(?:(?<=/)|\b){n}(?=\b)")
        if pat.search(text):
            removed.append(str(n))
            text = pat.sub("", text)
    for diff in off_rom:
        n = page_no + diff
        if n <= 0:
            continue
        for rom in {_int_to_roman(n), _int_to_roman(n).lower()}:
            pat = re.compile(rf"(?:(?<=/)|\b){rom}(?=\b)")
            if pat.search(text):
                removed.append(rom)
                text = pat.sub("", text)
    text = re.sub(r"\s{2,}", " ", text).strip()
    return text, removed

# splits page indices into odd and even lists (some headers/footers differ by parity)
def _split_even_odd(n: int):
    odd, even = [], []
    for i in range(n):
        (odd if (i + 1) % 2 else even).append(i)
    return odd, even


# detects repeating header/footer lines across a set of pages based on frequency threshold
def _detect_repeating(lines: List[List[str]], idxs: List[int], thr: float):
    cnt_head, cnt_foot = Counter(), Counter()
    for i in idxs:
        page = lines[i]
        for l in page[:TOP_N]:
            cnt_head[l] += 1
        for l in page[-BOT_N:]:
            cnt_foot[l] += 1
    min_hits = round(len(idxs) * thr)
    heads = [t for t, c in cnt_head.items() if c >= min_hits]
    foots = [t for t, c in cnt_foot.items() if c >= min_hits]
    return heads, foots

# main entry point to clean pages by removing page numbers and repeating headers/footers
def clean_pages(pages: List[Dict], threshold: float = 0.75, verbose: bool = False):
    report = {"page_numbers": [], "headers": [], "footers": []}

    # compute likely numeric and roman page-number offsets
    dec_off, rom_off = _collect_token_diffs(pages)
    off_dec = _valid_offsets(dec_off, len(pages))
    off_rom = _valid_offsets(rom_off, len(pages))

    # strip page numbers from top/bottom lines and keep a report of removals
    for page_idx, page in enumerate(pages, start=1):
        new_lines = []
        for line_idx, line in enumerate(page["lines"]):
            if line_idx < TOP_N or line_idx >= len(page["lines"]) - BOT_N:
                orig = line["text"]
                cleaned, removed = _strip_page_nums(orig, page_idx, off_dec, off_rom)
                if removed and verbose:
                    print(f"[Seite {page_idx}] entferne Token {removed} aus Zeile: '{orig}'")
                if removed:
                    report["page_numbers"].extend((page_idx, tok) for tok in removed)
                if cleaned:
                    new_lines.append({**line, "text": cleaned})
            else:
                new_lines.append(line)
        page["lines"] = new_lines

    # prepare lowercase copies for robust header/footer matching
    lower_lines = [[l["text"].lower() for l in p["lines"]] for p in pages]
    odd_idx, even_idx = _split_even_odd(len(pages))
    odd_heads, odd_foots = _detect_repeating(lower_lines, odd_idx, threshold)
    even_heads, even_foots = _detect_repeating(lower_lines, even_idx, threshold)

    # remove lines that match detected repeating headers/footers, tracking a report
    for i, page in enumerate(pages):
        if not page["lines"]:
            continue
        targets_h = odd_heads if (i + 1) % 2 else even_heads
        targets_f = odd_foots if (i + 1) % 2 else even_foots

        top_block = list(range(min(TOP_N, len(page["lines"]))))
        for idx in reversed(top_block):
            if page["lines"][idx]["text"].lower() in targets_h:
                if verbose:
                    print(f"[Seite {i+1}] entferne Header: '{page['lines'][idx]['text']}'")
                report["headers"].append((i + 1, page["lines"][idx]["text"]))
                del page["lines"][idx]

        bottom_block = list(range(max(0, len(page["lines"]) - BOT_N), len(page["lines"])))
        for idx in reversed(bottom_block):
            if page["lines"][idx]["text"].lower() in targets_f:
                if verbose:
                    print(f"[Seite {i+1}] entferne Footer: '{page['lines'][idx]['text']}'")
                report["footers"].append((i + 1, page["lines"][idx]["text"]))
                del page["lines"][idx]

    # optional verbose summary and final result
    if verbose:
        print("\nZusammenfassung → Seitenzahlen:", len(report["page_numbers"]))
        print("Headers:", len(report["headers"]), "Footers:", len(report["footers"]))
    return pages, report