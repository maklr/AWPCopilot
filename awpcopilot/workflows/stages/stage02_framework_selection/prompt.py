# awpcopilot/workflows/stages/stage02_framework_selection/prompt.py
from awpcopilot.config import IMPLEMENTED_FRAMEWORKS, FRAMEWORK_DISPLAY_NAMES

# key that identifies the current workflow stage name
STAGE_KEY  = "Framework Selection"


# helper function to get a user-friendly display name for a framework key
def _display_name(key: str) -> str:
    return FRAMEWORK_DISPLAY_NAMES.get(
        key,
        key.replace("_", " ").replace("-", " ").title()
    )

# helper function to join a list of items into a human-readable string
def _human_join(items: list[str], sep: str = ", ", last: str = " and ") -> str:
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    return sep.join(items[:-1]) + last + items[-1]

# helper function to build a formatted string of all supported frameworks
def _supported_frameworks_str() -> str:
    names = sorted((_display_name(k) for k in IMPLEMENTED_FRAMEWORKS))
    return _human_join(names)
    
# function that returns the localized welcome message for framework selection
def get_welcome_message(lan: str) -> str:    
    if lan == "de":
        return (
            "Super. Ich kenne jetzt den Prüfungsscope und die Bereiche, die du "
            "behandeln möchtest. Als nächstes wählen wir die Referenzrahmen aus. "
            "Ich kann nur mit Frameworks arbeiten, die du mir bereitstellst. "
            "Klicke unten links auf den Button, um eine Framework-PDF auszuwählen. "
            "Nachdem ich die Datei geprüft habe, wirst du gebeten, sie in die "
            "Vektor-Datenbank hochzuladen. Ist der Upload abgeschlossen, erscheint "
            "an derselben Stelle ein neuer Button. Klicke ihn an, um das Framework "
            "für die nächsten Schritte zu aktivieren. Bitte lade jetzt dein erstes "
            "Framework hoch. Wenn du Empfehlungen brauchst, frage mich einfach."
        )
    else:
        frameworks_str = _supported_frameworks_str()
        return (
            "Great. I now know your audit scope and the areas you want to address. "
            "The next task is to choose the reference frameworks. "
            "I can only work with frameworks that you supply.\n\n"
            f"Currently only supported pdf frameworks are {frameworks_str}.\n\n"
            "Use the button at the bottom left to select a framework PDF. "
            "After I have parsed and validated the file you will be prompted to "
            "upload it to the vector database. When the upload is finished a new "
            "button will appear in the same corner. Click that button to activate "
            "the framework for the next steps. Please upload your first framework "
            "now. If you would like recommendations, just ask me."
        )