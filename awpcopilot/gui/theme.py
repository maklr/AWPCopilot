# awpcopilot/gui/theme.py

# color palette definitions for consistent ui styling
PRIMARY = "#1e1e1e"
ICON_GREEN = "#173527"
INPUT_BG = "#2E3833"
MODEL_NAME_GREEN = "#596C63"
SECONDARY = "#2b2b2b"
ACCENT = "#3772ff"

def user_color()     -> str: return INPUT_BG
def ai_color()       -> str: return ICON_GREEN
def window_color()   -> str: return PRIMARY
def icon_color()     -> str: return ICON_GREEN
def input_bg_color() -> str: return INPUT_BG
def model_name_color() -> str: return MODEL_NAME_GREEN