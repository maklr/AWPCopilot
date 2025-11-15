# awpcopilot/workflows/stages/stage02_framework_selection/pipeline/processors/pdf_reader.py
import pdfplumber

# groups raw character objects from pdfplumber into lines based on vertical proximity
def group_chars_to_lines(chars, y_tol=3):
    lines = []
    chars_sorted = sorted(chars, key=lambda c: (c["x0"],))
    for ch in chars_sorted:
        placed = False
        for line in lines:
            if abs(ch["top"] - line["y0"]) <= y_tol:
                line["chars"].append(ch)
                placed = True
                break
        if not placed:
            lines.append({"y0": ch["top"], "chars": [ch]})

    result = []
    for line in sorted(lines, key=lambda l: l["y0"]):
        chars_line = sorted(line["chars"], key=lambda c: c["x0"])
        text = "".join(c["text"] for c in chars_line).strip()
        fontsize = sum(c["size"] for c in chars_line) / len(chars_line)
        result.append({"text": text, "fontsize": fontsize})

    return result


# extracts text lines with font size information from all pages of a pdf file
def ingest_pdf(path: str):
    pages = []
    with pdfplumber.open(path) as pdf:
        for idx, page in enumerate(pdf.pages, start=1):
            chars = page.chars
            lines = group_chars_to_lines(chars)
            pages.append({"page_num": idx, "lines": lines})
    return pages