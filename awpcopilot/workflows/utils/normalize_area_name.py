import re

# normalize area names by cleaning special characters and applying title case
def normalize_area_name(text: str) -> str:
    # remove leading bullets, dashes, or whitespace
    text = re.sub(r"^[\s•\-]+", "", text)
    # strip spaces, lowercase, then title case for consistency
    return text.strip().lower().title()