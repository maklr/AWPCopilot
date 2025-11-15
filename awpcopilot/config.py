# awpcopilot/config.py
from pathlib import Path
import sys
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
import os
import re
from platformdirs import user_data_dir
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

from awpcopilot.workflows.utils.utils import log_info

# determine project root; in a frozen/pyinstaller build use the temp bundle dir, otherwise use repo root
if hasattr(sys, "_MEIPASS"):
    PROJECT_ROOT = Path(sys._MEIPASS)
else:
    PROJECT_ROOT = Path(__file__).resolve().parents[2]

# pydantic settings model loading config from env and .env
class Settings(BaseSettings):
    ai_backend: str = Field("ollama", alias="AI_BACKEND")
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        extra="ignore",
        populate_by_name=True
    )

# instantiate settings once so other modules can import configuration
settings = Settings()

# fail fast if openai backend is selected but no credentials are provided
if settings.ai_backend == "openai" and not settings.openai_api_key:
    raise RuntimeError(
        "OPENAI_API_KEY missing. Please create .env containing OPENAI_API_KEY or set the environment variable."
    )

# application name used for os-specific data directories
APP_NAME = "awpcopilot"

# resolve and create the application data directory (can be overridden by env var)
def get_data_dir() -> Path:
    override = os.getenv("AWPCOPILOT_DATA_DIR")
    if override:
        p = Path(override)
    else:
        # plattformabhängiger standardpfad (mac: ~/library/application support/awpcopilot
        # windows: %localappdata%\\awpcopilot)
        p = Path(user_data_dir(APP_NAME))
    p.mkdir(parents=True, exist_ok=True)
    return p

# cache the resolved data directory for reuse
DATA_DIR = get_data_dir()

# base paths used throughout the app
BASE_DIR = Path(__file__).resolve().parent 
UPLOAD_DIR = DATA_DIR / "session_user_upload"
VECTORSTORE_DIR_WITHOUT_EMB_NAME = DATA_DIR / "vectorstores"
FRAMEWORK_DIR = DATA_DIR / "framework"
ICON_DIR = BASE_DIR / "icons" 
STAGES_DIR = BASE_DIR / "workflows" / "stages" 

# list of frameworks the app can actually process and their display names
IMPLEMENTED_FRAMEWORKS: set[str] = {"nist", "iso27k2"}
FRAMEWORK_DISPLAY_NAMES: dict[str, str] = {
    "nist": "NIST Cybersecurity Framework 2.0",
    "iso27k2": "ISO/IEC 27002",
}

# detect supported framework key from an incoming pdf file name
def is_supported_pdf(file_path: Path) -> str:
    log_info("Check if framework is supported")
    name_up = file_path.name.upper()
    if "DORA" in name_up:
        key = "dora"
    elif "NIST-CSF" in name_up or "NIST CSF" in name_up:
        key = "nist"
    elif "ISO-27002" in name_up or "ISO 27002" in name_up:
        key = "iso27k2"
    else:
        key = "generic"
    if key not in IMPLEMENTED_FRAMEWORKS:
        log_info(f"Framework {key} not supported, abort")
        return None
    log_info(f"Framework {key} detected")
    return key   

# accepted framework inputs and their matching regexes (used to parse user choices)
ACCEPTED_FRAMEWORKS = [
    ("DORA (en)", re.compile(r"dora(?:[_\s]?en)?", re.IGNORECASE)),    
    ("NIST CSF 2.0", re.compile(
            r"nist"
            r"(?:[_\s-]?csf)?"
            r"(?:[_\s-]?\d+(?:\.\d+)?)?"
            , re.IGNORECASE
        )
    ),
    ("ISO/IEC 27002 (en)", re.compile(
        r"iso(?:[_\s-]?iec)?[_\s-]?27002(?:[_\s-]?en)?",
        re.IGNORECASE
    )),
]

# generic heading regexes for fallback parsing
GENERIC_HEADING_PATTERNS = [
    r'^(?:Article|Art\.)\s*\d+',
    r'^[A-Z]{2,5}\.[A-Z]{2,3}-\d{2}',
]

# dora-specific heading patterns and their semantic labels
DORA_HEADING_PATTERNS = [
    (r'^CHAPTER\s+[IVX]+$', "chapter"),
    (r'^Article\s+\d+\b(?!\s*(?:,|of\b))(?:\s+[-–—:]\s*.+)?$', "article"),
    (r'^[0-9]+\.\s*', "point"),
    (r'^\([a-z]\)\s', "letter"),
    (r'^\(([ivxlcdm]+)\)\s', "roman"),
]

# nist csf heading patterns and labels
NIST_HEADING_PATTERNS = [
    (r'^(?:GOVERN|IDENTIFY|PROTECT|DETECT|RESPOND|RECOVER)\s*\([A-Z]{2}\):', "area"),
    (r'^[•–\-\*]\s*[A-Za-z ].+\([A-Z]{2}\.[A-Z]{2}\):', "subtheme"),
    (r'^[A-Z]{2}\.[A-Z]{2}-\d{2}:', "control"),
    (r'^Appendix\s+[A-Z]\b', "appendix"),
]

# iso/iec 27002 heading patterns and labels
ISO27K2_HEADING_PATTERNS = [
    (r'^\s*[5-8]\.\d{1,2}\s+.+$', "control"),
    (r'^\s*(Control|Purpose|Guidance|Other information)\s*$', "block"),
    (r'^\s*(?!(?:The|Any|When|Rules)\b)[A-Z][A-Za-z0-9/ \-]{2,80}\s*$', "guidance_topic"),
    (r'^\s*[a-z]\)\s+', "guidance_letter"),
]

# defines semantic ordering for each framework when chunking content
BOUNDARY_LEVELS = {
    "nist": ["area", "subtheme", "control", "appendix"],
    "dora": ["chapter", "article", "point"],
    "iso27k2" : ["control", "block", "guidance_topic"], #, "guidance_letter"
    "generic": ["generic"],
}

# maps framework key to the regex patterns used to detect headings
HEADING_PATTERNS = {
    "nist": NIST_HEADING_PATTERNS,
    "dora": DORA_HEADING_PATTERNS,
    "iso27k2": ISO27K2_HEADING_PATTERNS,
    "generic": GENERIC_HEADING_PATTERNS,
}

# content boundaries define the main body to extract for each framework
CONTENT_BOUNDARIES = {
    "dora": {
        "start": "CHAPTER II ICT risk management Section I Article 5 Governance and organisation 1.Financial entities shall",
        "end":   "as applicable, of the cessation of their membership, once it takes effect.",
    },
    "nist": {
        "start": "GOVERN (GV): The organization’s cybersecurity risk management strategy, expectations, and policy are established, communicated, and monitored",
        "end":   "RC.CO-04: Public updates on incident recovery are shared using approved methods and messaging",
    },
    "iso27k2": {
        "start": "5 Organizational controls 5.1 Policies for information security",
        "end": "such tests can impact for example the integrity of code or lead to disclosure of any sensitive information held in such environments.",
    }
}

# threshold to treat font size changes as significant while parsing
FONT_SIZE_DIFF_THRESHOLD = 2.0

# file naming helpers for exported chunk spreadsheets
EXCEL_PREFIX    = "chunks_"
EXCEL_EXTENSION = ".xlsx"
