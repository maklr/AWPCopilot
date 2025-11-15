# awpcopilot/workflows/stages/stage06_workstep_development/prompt.py
from awpcopilot.state import get_areas

# name of the current workflow stage used for routing and ui
STAGE_KEY  = "Workstep Development"

# builds a welcome message listing the selected areas and instructions for the user
def get_welcome_message(lan: str) -> str:
    # fetch areas currently in session state
    areas = get_areas()
    # format the area list as a bullet list
    area_formatted_list = '\n'.join('• ' + area for area in areas)
    
    if lan == "en":
        message = "For the audit we have now selected the contorls for each area. Please provide me one area at a time and we will rewrite the selected controls into actionable worksteps.\n\n The areas we have selected are:\n\n"
    else:
        message = "Wir haben für das Audit nun die Kontrollen für jeden Bereich ausgewählt. Bitte nenne mir jeweils einen Bereich, und wir werden die ausgewählten Kontrollen in umsetzbare Arbeitsschritte umschreiben.\n\n Die ausgewählten Bereiche sind:\n\n"
        
    return message + area_formatted_list