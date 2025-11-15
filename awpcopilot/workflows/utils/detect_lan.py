# awpcopilot/workflows/detect_lan.py
from langdetect import detect_langs, DetectorFactory

# fix random seed for consistent language detection
DetectorFactory.seed = 0

# current session language (default english)
_current_lang = "en"

# thresholds for language detection confidence and text length
_CONFIDENCE = 0.85
_MIN_LEN    = 6

# try to detect language safely, fallback to current session language
def _safe_detect(text: str) -> str:
    try:
        if len(text.split()) < _MIN_LEN:
            return _current_lang

        best = detect_langs(text)[0]
        if best.prob >= _CONFIDENCE:
            return best.lang
    except Exception:
        pass

    return _current_lang

# update global session language based on given text
def set_session_language_by_text(text: str) -> None:
    global _current_lang
    _current_lang = _safe_detect(text)

# get current session language
def get_session_language() -> str:
    return _current_lang

# return language-specific instruction for llm prompts
def language_hint(_: str | None = None) -> str:
    return {"de": "Antworte auf Deutsch.",
    }.get(_current_lang, "Answer in English.")

# detect language of given text (wrapper for safe detect)
def detect_language(text: str) -> str:
    return _safe_detect(text)