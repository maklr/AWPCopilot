# awpcopilot/workflows/stages/stage03_relevance_filtering/prompt.py
from awpcopilot.state import get_areas

# name of the current workflow stage used for routing and ui display
STAGE_KEY  = "Relevance Filtering"

# builds a localized welcome message including the list of selected areas
def get_welcome_message(lan: str) -> str:
    areas = get_areas()
    area_formatted_list = '\n'.join('• ' + area for area in areas)
    
    if lan == "en":
        message = "For the audit we have worked out the following areas. Please provide me one area at a time and we will extract from the provided frameworks the most relevant controls.\n\n The areas we have selected are:\n\n"
    else:
        message = "Für das aktuelle Audit haben wir die folgenden Themenbereiche ausgesucht. Bitte gib mir nun nach einander je einen Themenbereich und ich werde dir die relevantesten controllen aus den bereit gestellten Dokumenten extrahieren. \n\n Hier noch einmal die Themenblöcke:\n\n"
        
    return message + area_formatted_list