# AWPCopilot

AWPCopilot is a prototype developed in Python as part of the Master's thesis by Marwin Klöfer. It is designed to support internal auditors in the creation of **Audit Work Programs (AWPs)** by following a *copilot approach*: the tool does not replace professional judgment but provides structured assistance throughout the preparation process, thus the name **AWPCopilot**.

---

# Table of Contents

- [Architecture](#architecture)
- [Components](#components)
- [Prerequisites](#prerequisites)
- [Compilation](#compilation)
- [Installation](#installation)
- [Usage Commands](#usage-commands)
- [Usage Guide](#usage-guide)

---

# Architecture

<p align="center"> <img src="screenshots/Artefact_Architecture.png" alt="Architecture Image" width="600"> </p>

User interaction goes through the ***GUI*** (see images [Usage Guide](#usage-guide)) to guide through the implemented architecture in four phases:

1. **Context Definition**

   - The auditor defines the audit scope.
   - The tool generates thematic audit areas, which the auditor can refine and approve.
2. **Source Indexing**

   - The tool recommends possible frameworks based on the defined scope.
   - Auditors upload the relevant framework documents (PDF).
   - Documents are cleaned, segmented, and stored in a **local ChromaDB vector database** with embeddings to enable semantic search.
3. **Control Retrieval**

   - For each audit area, relevant controls are identified using a **hybrid retrieval strategy** (semantic similarity + keyword search).
   - Results are grouped by framework, ranked, and presented to the auditor for review and approval.
4. **Augmented Generation**

   - The approved controls are transformed into **scope-specific worksteps** using few-shot prompting.
   - Suggested worksteps are validated by the auditor before final export into Excel.

The architecture is built around an **adapter-based approach** for language and embedding models, allowing organizations to flexibly choose which AI infrastructure they want to use. This ensures **data control** and avoids dependency on external providers. New adapters can be added by implementing the required functions outlined in ``awpcopilot/adapters/base.py``.

---

# Components

```
awpcopilot/                               # Project root
├── adapters                              # Model adapters (LLMs & embeddings)
│   ├── base.py
│   ├── factory.py
│   ├── local_ollama.py
│   └── openai.py
├── awpcopilot_launcher.py
├── config.py
├── gui                                   # Graphical User Interface
│   ├── components                        # Reusable UI components
│   │   ├── bubbles.py
│   │   ├── chat_view.py
│   │   ├── inputbar.py
│   │   ├── popup.py
│   │   ├── sidebar.py
│   │   ├── stepbar.py
│   │   └── titlebar.py
│   ├── pages                              # Page-level views
│   │   └── chat_page.py
│   ├── services                           # UI-triggered background logic
│   │   ├── answer_worker.py
│   │   ├── download_audit_work_program_excel.py
│   │   ├── handle_special_ai_submit.py
│   │   ├── handle_special_user_submit.py
│   │   ├── handle_user_file_upload.py
│   │   └── history_store.py
│   ├── theme.py
│   └── windows                            # Window containers
│       └── chat_window.py
├── icons                                  # App icons/assets
├── state.py
└── workflows                              # Core workflow (4 stages; includes answer dispatcher)
    ├── answer_stage.py
    ├── query.py
    ├── stages                             # Stage implementations
    │   ├── stage01_scope_definition       # 1) Scope Definition
    │   │   ├── answer.py
    │   │   ├── pipeline                   # Scope → areas generation
    │   │   │   └── generate_audit_areas_from_scope.py
    │   │   └── prompt.py
    │   ├── stage02_framework_selection    # 2) Framework Selection & Indexing
    │   │   ├── answer.py
    │   │   ├── pipeline                   # PDF → chunks → vector DB
    │   │   │   ├── generating_framework_suggestions_based_on_scope_and_context.py
    │   │   │   ├── pipeline_runner_pdf_to_vector_db.py
    │   │   │   └── processors             # Indexing processors
    │   │   │       ├── chunker.py
    │   │   │       ├── cleaner.py
    │   │   │       ├── excel_exporter.py
    │   │   │       ├── heading_detector.py
    │   │   │       ├── lc_doc_converter.py
    │   │   │       ├── pdf_reader.py
    │   │   │       ├── trimmer.py
    │   │   │       └── vector_store_builder.py
    │   │   └── prompt.py
    │   ├── stage03_relevance_filtering    # 3) Relevance Filtering
    │   │   ├── answer.py
    │   │   ├── pipeline                   # Retrieval/search pipeline
    │   │   │   ├── area_synonyms.py
    │   │   │   ├── generate_synonyms_for_control_area_search.py
    │   │   │   ├── generate_synthetic_area_from_area.py
    │   │   │   ├── retrieve_controls_for_all_frameworks.py
    │   │   │   ├── retrieve_controls_for_an_area_and_framework.py
    │   │   │   ├── search_db_with_keywords.py
    │   │   │   └── search_db_with_similarity.py
    │   │   └── prompt.py
    │   └── stage04_workstep_development   # 4) Workstep Development
    │       ├── answer.py
    │       ├── pipeline                   # Workstep generation
    │       │   └── generate_worksteps_for_an_area_from_controls.py
    │       └── prompt.py
    └── utils                              # Shared utilities
        ├── detect_lan.py
        ├── normalize_area_name.py
        ├── opening_db.py
        ├── prompt_stage.py
        ├── rolling_summary.py
        ├── states.py
        ├── utils.py
        └── welcome_messages.py
```

---

# Prerequisites

Clone the GitLab repository onto your machine. Install the required dependencies ``poetry install`` and ensure that the environment requirements stated in ``pyproject.toml`` are met. Furthermore the build requires an ``.env`` file in the project root.

* If you choose ``AI_BACKEND=openai``, make sure you have a valid OpenAI API key.
* If you choose ``AI_BACKEND=ollama``, ensure that Ollama is installed locally and that the referenced models are available.

Below is a template you can use:

```bash
# Backend selection (options: ollama | openai)
AI_BACKEND=openai

# OpenAI API Key (only required if AI_BACKEND=openai)
OPENAI_API_KEY=sk-...

# Local Ollama models (only required if AI_BACKEND=ollama)
OLLAMA_EMBED_MODEL=mxbai-embed-large
OLLAMA_CHAT_MODEL=llama3:latest
```

---

# Compilation

Once the prerequisites are done, call ``poetry run pyinstaller --clean awpcopilot.spec`` for the first compilation (or ``awpcoilot_win.spec`` for windows). The compiled program can be found in the ``awpcopilot/dist/AWPCopilot.app``. Call ``rm -rf ~/Library/"Application Support"/awpcopilot build dist && poetry run pyinstaller --clean awpcopilot.spec`` if you want to cleanly recompile the build.

---

# Installation

A precompiled version for Windows and macOS operating systems can be found in the ``releases`` folder. Once downloaded, start the tool via the commandline as described in the subsequent section.

---

# Usage Commands

***Windows***:
Execute the ``awpcopilot.exe``

Start the application without compilation:

```bash
poetry run python awpcopilot/awpcopilot_launcher.py 
```

***macOS***:
Starting the application (after compiling):

```bash
./dist/AWPCopilot.app/Contents/MacOS/awpcopilot
```

Start the application (precompiled release):

```bash
./releases/os_mac/AWPCopilot.app/Contents/MacOS/awpcopilot
```

-> As not all libraries are compiled into the project the starting phase can take a few seconds.

Start the application without compilation:

```bash
poetry run python awpcopilot/awpcopilot_launcher.py 
```

Removing local DB to start fresh:

```bash
rm -rf ~/Library/"Application Support"/awpcopilot
```

# Usage Guide

Once the user starts the application, the following start screen is displayed:

<p align="center"> <img src="screenshots/Start_Screen.png" alt="Screenshot Start Screen" width="600"> </p>
At this point, the graphical user interface (GUI) becomes visible. The interface has been designed specifically for the use case of replicating the underlying audit process. Upon starting, the user is welcomed with an introductory message and clear instructions on what the tool requires as input.

Throughout the whole process, the user has the opportunity to switch between models that have been connected to the tool via an adapter. The default models are the OpenAI ones but can be changed in the ``.env`` file.

<p align="center"> <img src="screenshots/Model_Selection_Screen.png" alt="Screenshot Start Screen" width="600"> </p>

The process begins by asking for the scope of the audit. The provided scope determines how the workflow will continue.
Once the scope is defined, the tool automatically generates a list of audit areas derived from the description. These areas can be customized by the user before confirmation.

<p align="center"> <img src="screenshots/Scope_Provided_Areas_Refined_Screen.png" alt="Screenshot Audit Area Confirmation" width="600"> </p>
The confirmed areas then structure the following steps. After confirmation, the process bar at the top indicates that the next stage, Framework Selection, is unlocked.
When the user enters the Framework Selection stage, the following screen appears:
<p align="center"> <img src="screenshots/Framework_Selection_Start_Screen.png" alt="Screenshot Framework Upload" width="600"> </p>
Here, the user receives instructions on how to proceed. Frameworks must either be uploaded or identified based on the earlier-defined scope and areas. In this prototype version, the supported frameworks are limited to ISO 27002 and the NIST Cybersecurity Framework. The user may upload PDF documents, which are then recognized by the tool and assigned to the corresponding frameworks.
In addition, the tool can assist the auditor by providing recommendations for potential sources based on the given scope and audit areas. This guidance helps the user identify suitable frameworks or documents as a foundation for the audit process:
<p align="center"> <img src="screenshots/Source_Recommendation_Screen.png" alt="Screenshot Source Recommendation" width="600"> </p>
Once the auditor has decided which sources to use, they must upload them manually to ensure a comprehensive and up-to-date knowledge base. After uploading, the tool confirms the identification of the framework and requires the user to approve the import. Once approved, the documents are stored in the internal database.
<p align="center"> <img src="screenshots/Framework_Upload_Identification_Screen.png" alt="Screenshot Framework Identification after Upload" width="600"> </p>
In the next step, the uploaded frameworks become selectable. On the bottom left side of the interface, the user can activate one or multiple frameworks. Once activated, the Relevance Filtering step is unlocked in the workflow.
<p align="center"> <img src="screenshots/Framework_Selection_Choice_Screen.png" alt="Screenshot Selection of Uploaded Frameworks" width="600"> </p>
During Relevance Filtering, the user can select one of the previously defined audit areas. The tool applies its retrieval algorithm to identify the relevant controls from the chosen frameworks. The user then has the option to confirm or reject individual controls using checkboxes.
<p align="center"> <img src="screenshots/Controls_Retrieval_Screen.png" alt="Screenshot Control Retrieval and Confirmation" width="600"> </p>
After confirming all relevant controls for all areas, the workflow continues with Workstep Formulation.
In this phase, the tool generates specific worksteps based on the previously selected controls. These worksteps serve as actionable tasks. Similar to the earlier phase, the user can either accept or reject each proposed workstep.
<p align="center"> <img src="screenshots/Work_Step_Selection_Screen.png" alt="Screenshot Workstep Formulation" width="600"> </p>
Once all worksteps are confirmed, the process reaches its final stage. At this point, the user is provided with the option to download the complete Audit Work Program (AWP) in Excel format.
<p align="center"> <img src="screenshots/Download_Choice_Screen.png" alt="Screenshot Download Final AWP" width="600"> </p>
This concludes the workflow: starting with defining the scope, creating audit areas, selecting and filtering frameworks, retrieving relevant controls, formulating concrete worksteps, and finally exporting the structured output into a usable file format.
