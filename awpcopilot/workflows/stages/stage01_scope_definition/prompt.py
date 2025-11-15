# awpcopilot/workflows/stages/stage01_scope_definition/prompt.py

# key that identifies the current workflow stage name
STAGE_KEY = "Scope Definition"

# english welcome message shown to users entering the scope definition stage
WELCOME_MESSAGE_EN = (
    "Hi, I’m **AWPCopilot**, your copilot for designing audit work programs.\n"
    "As your **co-pilot**, I sit in the right seat: you keep your hands on the steering-wheel, "
    "I read the instruments and suggest routes. You decide, I support. "
    "Every decision is yours and you always have the last word. "
    "To create this guidance I combine several AI techniques to turn your inputs into a tailored, step-by-step audit plan.\n\n"
    "You are now in **Scope Definition**, the first of four chat stages we will go through together.\n"
    "To launch the creation pipeline, please provide a clear and detailed description of:\n"
    "• the **scope** of the audit\n"
    "• the **objectives** you need to achieve\n\n"
    "The richer your input, the better I can adapt every subsequent step to your needs.\n"
    "Once you submit your description, I will identify the key audit areas, and these areas will become "
    "the backbone of the work program we build side by side.\n\n"
    "Feel free to paste or type your audit description whenever you’re ready."
)

# german welcome message shown to users entering the scope definition stage
WELCOME_MESSAGE_DE = (
    "Hi, ich bin **AWPCopilot**, dein Copilot für die Erstellung von Audit-Workprogrammen.\n"
    "Als dein **Co-Pilot** sitze ich auf dem rechten Sitz: Du behältst die Hände am Steuer, "
    "ich lese die Instrumente und schlage Routen vor. Du entscheidest, ich unterstütze. "
    "Jede Entscheidung liegt bei dir und du hast immer das letzte Wort.\n"
    "Um diese Unterstützung zu erstellen, setzte ich mehrere KI-Techniken ein, um deine Eingaben in einen maßgeschneiderten, schrittweisen Audit-Plan zu verwandeln.\n\n"
    "Du befindest dich jetzt in **Scope Definition**, dem ersten von vier Chat-Abschnitten, die wir gemeinsam durchlaufen.\n"
    "Um die Erstellungspipeline zu starten, gib mir bitte eine klare und detaillierte Beschreibung von:\n"
    "• dem **Scope** des Audits\n"
    "• den **Objectives**, die erreicht werden sollen\n\n"
    "Je mehr Informationen du lieferst, desto besser kann ich jeden weiteren Schritt auf deine Bedürfnisse abstimmen.\n"
    "Sobald du deine Beschreibung sendest, identifiziere ich die zentralen Audit-Bereiche. Diese Bereiche bilden das Rückgrat des Workprogramms, das wir Seite an Seite entwickeln.\n\n"
    "Füge deine Audit-Beschreibung einfach hier ein oder tippe sie ein, sobald du bereit bist."
)


# function that returns the localized welcome message based on the provided language code
def get_welcome_message(lan: str) -> str:
    if lan == "en":
        return WELCOME_MESSAGE_EN
    else:
        return WELCOME_MESSAGE_DE