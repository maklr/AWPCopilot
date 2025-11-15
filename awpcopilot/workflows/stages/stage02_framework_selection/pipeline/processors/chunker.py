# awpcopilot/workflows/stages/stage02_framework_selection/pipeline/processors/chunker.py
import logging
import re
from awpcopilot import config

# splits a document into hierarchical text chunks based on detected headings and framework-specific levels
def chunk_document(pages, headings, source, framework): 
    # map page number to page content for quick access
    page_map = {p["page_num"]: p for p in pages}
    # remember the last page number for boundary calculations
    last_page = pages[-1]["page_num"]
    # define an artificial end sentinel at the end of the last page
    doc_end = {"page": last_page, "line_idx": len(page_map[last_page]["lines"])}

    # sort headings by their position in the document
    sorted_h = sorted(headings, key=lambda h: (h["page"], h["line_idx"]))

    # load the heading level order for this framework
    levels = config.BOUNDARY_LEVELS.get(framework, [])
    if not levels:
        logging.warning(f"No BOUNDARY_LEVELS for framework '{framework}'")
        return []

    # group headings by their level for efficient lookup
    by_level = { lvl: [h for h in sorted_h if h["level"]==lvl] for lvl in levels }

    # extracts and cleans text between two positions (start, end) across pages
    def extract_text(start, end):
        texts, pages_used = [], []
        # iterate through each page in the range
        for pg in range(start["page"], end["page"] + 1):
            lines = page_map[pg]["lines"]
            # compute slice indices per page boundary
            lo = start["line_idx"] if pg == start["page"] else 0
            hi = end["line_idx"]   if pg == end["page"]   else len(lines)
            # collect and normalize each line
            for ln in lines[lo:hi]:
                raw = ln["text"]
                # strip bullet glyphs often produced by pdf extraction
                txt = re.sub(r'^(?:o|•)\s*', "", raw).strip()
                texts.append(txt)
            pages_used.append(pg)

        # join lines into a paragraph-like string
        raw = " ".join(texts).strip()
        # collapse duplicate whitespace
        cleaned = re.sub(r'\s{2,}', " ", raw)
        return cleaned, pages_used[0], pages_used[-1]

    # checks that a heading-like dict contains a text field
    def _has_text(h) -> bool:
        return isinstance(h, dict) and isinstance(h.get("text"), str)

    # joins non-empty title parts with commas
    def _join_nonempty(parts):
        return ", ".join([p for p in parts if p])

    # returns a normalized identifier text for a heading or empty string
    def get_id_text(h):
        if not _has_text(h):
            return ""
        return _get_id_text(h, framework)

    # normalizes a heading's text according to framework-specific patterns
    def _get_id_text(h, framework):
        raw = h["text"].strip()
        raw = re.sub(r'^[•–\-\*]\s*', "", raw)

        patterns = config.HEADING_PATTERNS[framework]
        for pat, level in patterns:
            if level == h["level"]:
                m = re.match(pat, raw)
                if m:
                    return m.group(0).strip()

        return raw.split(":", 1)[0].strip()

    # removes a trailing colon from a string
    def _clean_colon(s: str) -> str:
        return re.sub(r':\s*$', '', s).strip()

    # extracts a two-letter area code from text (e.g., "(ID)")
    def _get_area_code_from_text(t: str) -> str | None:
        m = re.search(r'\(([A-Z]{2})\)', t)
        return m.group(1) if m else None

    # derives a nist reference string from the current heading and its context
    def _get_nist_ref(context: list[dict], curr_h: dict) -> str | None:
        texts = []
        t = get_id_text(curr_h)
        if t:
            texts.append(t)
        for h in reversed(context):
            tt = get_id_text(h)
            if tt:
                texts.append(tt)
        if not texts:
            return None
        joined = ", ".join(texts)

        m = re.search(r'\b[A-Z]{2}\.[A-Z]{2}-\d{2}\b', joined)
        if m:
            return f"NIST {m.group(0)}"

        m = re.search(r'\b[A-Z]{2}\.[A-Z]{2}\b', joined)
        if m:
            return f"NIST {m.group(0)}"

        area_heads = [h for h in context if h.get("level") == "area" and _has_text(h)]
        if area_heads:
            code = _get_area_code_from_text(get_id_text(area_heads[0])) or _get_area_code_from_text(joined)
            if code:
                return f"NIST {code}"

        return None

    # derives an iso/iec 27002 reference string based on control and block headings
    def _get_iso27k2_ref(context: list[dict], curr_h: dict) -> str | None:
        control_h = curr_h if curr_h.get("level") == "control" and _has_text(curr_h) else None
        if not control_h:
            for h in reversed(context):
                if h.get("level") == "control" and _has_text(h):
                    control_h = h
                    break
        if not control_h:
            return None

        ctrl_txt = get_id_text(control_h)
        m = re.search(r'\b([5-8]\.\d{1,2})\b', ctrl_txt)
        if not m:
            return None
        ctrl_num = m.group(1)

        block = None
        for h in context:
            if h.get("level") == "block" and _has_text(h):
                block = _clean_colon(get_id_text(h))
                break

        if block and block.lower() == "guidance":
            return f"ISO 27k2 {ctrl_num} Guidance"
        return f"ISO 27k2 {ctrl_num}"

    # determines which reference builder to use for the selected framework
    def _make_reference(framework: str, context: list[dict], curr_h: dict) -> str | None:
        if framework == "nist":
            return _get_nist_ref(context, curr_h)
        if framework == "iso27k2":
            return _get_iso27k2_ref(context, curr_h)
        return None

    # collects produced chunks
    chunks = []
    # monotonically increasing id for chunks
    counter = 1

    # recursively descends the heading hierarchy to produce chunks
    def recurse(level_idx, start_h, end_h, context):
        nonlocal counter
        lvl = levels[level_idx]
        heads = by_level.get(lvl, [])

        # select headings at this level that lie within the current segment
        seg = [
            h for h in heads
            if (h["page"], h["line_idx"]) >= (start_h["page"], start_h["line_idx"])
            and (h["page"], h["line_idx"]) <  (end_h["page"],   end_h["line_idx"])
        ]

        # if there are no sub-headings, extract a single chunk for this region
        if not seg:
            txt, ps, pe = extract_text(start_h, end_h)
            curr_id = get_id_text(start_h)
            full_title = _join_nonempty([*map(get_id_text, context), curr_id])
            ref = _make_reference(framework, context, start_h)

            chunk = {
                "id":         str(counter),
                "title":      full_title,
                "text":       txt,
                "source":     source,
                "page_start": ps,
                "page_end":   pe
            }
            if ref:
                chunk["reference"] = ref
            chunks.append(chunk)
            counter += 1
            return

        # otherwise, iterate sub-headings and recurse into deeper levels if present
        for i, h in enumerate(seg):
            same_next = seg[i+1] if i+1 < len(seg) else end_h

            if level_idx + 1 < len(levels):
                deeper = levels[level_idx + 1]
                deeper_heads = [
                    dh for dh in by_level.get(deeper, [])
                    if (h["page"], h["line_idx"]) < (dh["page"], dh["line_idx"]) < (same_next["page"], same_next["line_idx"])
                ]
                chunk_end = deeper_heads[0] if deeper_heads else same_next
            else:
                chunk_end = same_next

            txt, ps, pe = extract_text(h, chunk_end)

            ctx_ids = [get_id_text(c) for c in context]
            curr_id = get_id_text(h)
            full_title = _join_nonempty(ctx_ids + [curr_id])
            ref = _make_reference(framework, context, h)

            chunk = {
                "id":         str(counter),
                "title":      full_title,
                "text":       txt,
                "source":     source,
                "page_start": ps,
                "page_end":   pe
            }
            if ref:
                chunk["reference"] = ref
            chunks.append(chunk)
            counter += 1

            if level_idx + 1 < len(levels) and deeper_heads:
                recurse(level_idx+1, h, same_next, context + [h])

    # define a synthetic document start and kick off recursion over the whole doc
    start_dummy = {"page": 1, "line_idx": 0}
    recurse(0, start_dummy, {"page": pages[-1]["page_num"], "line_idx": len(page_map[pages[-1]["page_num"]]["lines"])}, [])

    # remove iso-derived chunks that likely represent tables (heuristic using '#')
    chunks = [
        c for c in chunks
        if c["text"].count("#") <= 4
    ]
    return chunks