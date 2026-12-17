# DocuGuide

**Intelligent Government Document and Application Assistance System**

DocuGuide is a student project that helps citizens understand selected **Karnataka government certificate services**: who can apply, which supporting documents are listed, what the fees and processing times are, and what steps an application goes through. Information is collected from the public Seva Sindhu portal, stored in a local JSON dataset, and presented through a bilingual (English / Kannada) web interface with a rule-based chatbot.

> **Disclaimer:** DocuGuide is a student project, **not** a government website. It does not accept applications, ask for login details, or issue certificates. Always confirm current requirements, fees and timelines on the official [Seva Sindhu](https://sevasindhu.karnataka.gov.in/) portal before applying.

---

## Table of contents

1. [Project details](#1-project-details)
2. [Team members](#2-team-members)
3. [Features](#3-features)
4. [Architecture](#4-architecture)
5. [Screenshots](#5-screenshots)
6. [Project structure](#6-project-structure)
7. [Data model](#7-data-model)
8. [How it works](#8-how-it-works)
9. [Tech stack](#9-tech-stack)
10. [Setup and running](#10-setup-and-running)
11. [Testing](#11-testing)
12. [Data collection workflow](#12-data-collection-workflow)
13. [Data quality and verification rules](#13-data-quality-and-verification-rules)
14. [Error handling](#14-error-handling)
15. [Privacy and responsible use](#15-privacy-and-responsible-use)
16. [Limitations and future work](#16-limitations-and-future-work)

---

## 1. Project details

| Item | Details |
|---|---|
| **Project name** | DocuGuide |
| **Domain** | E-governance / citizen services |
| **Region covered** | Karnataka, India |
| **Data source** | Seva Sindhu (`sevasindhu.karnataka.gov.in`), public service pop-ups |
| **Languages** | English and Kannada (UI labels) |
| **Interface** | Gradio 6 web app |
| **Services covered** | Income Certificate, Residence Certificate, Caste Certificate, Birth Certificate |

### Problem statement

Government service information is spread across portals and pop-ups, and is often hard to read. Citizens frequently do not know which documents to carry, what the fee is, how long it takes, or which certificate they need for a given purpose (scholarship, admission, loan, and so on).

### Objectives

- Collect public service information from Seva Sindhu in a conservative, permitted way.
- Store it in a clean, structured local dataset.
- Let users browse, search and ask questions about services in simple language.
- Recommend which certificates are generally useful for a given purpose.
- Be honest about uncertainty: clearly mark whether a record is verified, and never invent missing facts.

---

## 2. Team members

> Replace the placeholders below with your team's actual names, roll numbers and contributions. Roles are inferred from the project files.

| Member | Name | Roll no.| Role | Main files |
|---|---|---|---|
| Member 1 | J Navami | 4SO24CB027 | Data collection: scraping and extraction of Seva Sindhu pages | `scraper.py`, `test_popup.py`, `test_caste.py`, `test_residence.py`, `test_birth.py` |Dataset and data management: JSON conversion, validation, lookup | `convert_all_services.py`, `convert_to_json.py`, `validate_json.py`, `data_manager.py`, `data/` |
| Member 2| Thanusri | 4SO24CB029 |NLP and chatbot: entity/intent recognition and grounded answers | `nlp.py`, `chatbot.py`, `tests/test_chatbot.py` |
| Member 3 | Jessel Ruby Crasta| 4SO24CB028 |User interface: Gradio frontend, search, verification display | `app.py`, `tests/test_app.py` |
| Member 4 | Gladson Mascerenas | 4SO24CB025 | Bilingual support and purpose-based Service Finder | `i18n.py`, `service_finder.py`, `test_i18n.py`, `tests/test_service_finder.py` |
| Member 5| Haafil| 4SO24CB026 | Added a feature called "what service do u want"

**Guide / mentor:** Enter lecturer's name

**Institution:** St Joseph Engineering College, Mangaluru

**Department:** ICBS

**Branch:** Computer Science and Engineering (CSBS)

**Academic year:** Enter academic year

---

## 3. Features

- **Service browser:** pick a service and see eligibility, required documents, fees, processing time, procedure and official link in separate cards.
- **Tolerant search:** match service names with prefix matching and small spelling mistakes (for example `incme` finds *Income Certificate*). Generic words like "certificate" are ignored.
- **Interactive document checklist:** tick the documents you already have. Ticks are not stored or sent anywhere.
- **Verified / unverified labelling:** a record is shown as verified only when it has a valid check date **and** a `.gov.in` source URL. Unverified fees and processing times are hidden behind "Awaiting verification".
- **Chatbot:** answers questions about documents, eligibility, fees, service charges, processing time, application steps, acknowledgements, and specific document checks (for example "Is ration card required?").
- **Conversation memory:** follow-up questions reuse the service named earlier or selected in the Services tab.
- **Safe handling of unsupported services:** asking about a "Marriage Certificate" gets a clear "not in the dataset" reply instead of a wrong fuzzy match.
- **Service Finder ("Which service do I need?"):** choose a purpose (scholarship, college admission, government job, bank loan, farming) or describe it in your own words, and get suggested certificates.
- **Bilingual UI:** switch between English and Kannada; search text, checked documents and selected service are preserved on switching.
- **Safe link rendering:** only clean `http(s)` links on `.gov.in` hosts are rendered as clickable buttons; all text is escaped.
- **Resilient startup:** a missing or broken `services.json` shows a warning instead of crashing the app.

---

## 4. Architecture

### 4.1 System architecture

```mermaid
flowchart TD
    subgraph SRC["Data source"]
        SS["Seva Sindhu portal<br/>(public service pop-ups)"]
    end

    subgraph COLLECT["Data collection (offline scripts)"]
        PW["Playwright extractors<br/>test_popup / caste / residence / birth"]
        TXT["data/*.txt<br/>raw pop-up text"]
        CONV["convert_all_services.py"]
        VAL["validate_json.py"]
    end

    subgraph DATA["Local dataset"]
        SJ[("data/services.json")]
        PJ[("data/purposes.json")]
    end

    subgraph CORE["Core logic"]
        DM["data_manager.py<br/>load and lookup"]
        NLP["nlp.py<br/>entities and intents"]
        CB["chatbot.py<br/>grounded answers"]
        I18N["i18n.py<br/>EN / KN strings"]
        SF["service_finder.py<br/>purpose to services"]
    end

    subgraph UI["Gradio web app: app.py"]
        HOME["Home tab"]
        SERV["Services tab"]
        CHAT["Chatbot tab"]
        FIND["Which service do I need? tab"]
    end

    GT["Google Translate<br/>(deep-translator, Kannada only)"]
    USER(["Citizen / user"])

    SS --> PW --> TXT --> CONV --> SJ
    SJ --> VAL
    SJ --> DM
    DM --> NLP
    NLP --> CB
    DM --> CB
    SJ --> SF
    PJ --> SF
    SF -. "Kannada text" .-> GT
    I18N --> UI
    DM --> SERV
    CB --> CHAT
    SF --> FIND
    USER <--> UI
```

### 4.2 Chatbot request flow

```mermaid
sequenceDiagram
    participant U as User
    participant A as app.respond()
    participant N as nlp.parse_query()
    participant C as chatbot.answer_question()
    participant D as services.json

    U->>A: "What is the fee?" (service selected: Income Certificate)
    A->>A: Flatten Gradio history to plain text
    A->>N: parse message
    N-->>A: service, intent, document
    A->>A: Choose active service<br/>(message > selected > history)
    A->>C: message, history, context_service
    C->>D: look up record
    D-->>C: service record
    C-->>A: grounded answer + source + verification note
    A-->>U: answer (and updated active service)
```

### 4.3 Layers at a glance

| Layer | Files | Responsibility |
|---|---|---|
| Collection | `scraper.py`, `test_*.py` (Playwright), `convert_*.py` | Get public text from Seva Sindhu and turn it into JSON |
| Data | `data/services.json`, `data/purposes.json`, `data_manager.py` | Store, load and look up service records |
| NLP | `nlp.py` | Normalize text, find service and document entities, classify intent |
| Chatbot | `chatbot.py` | Build answers strictly from the dataset |
| Localization | `i18n.py`, `service_finder.py` | English / Kannada strings and translation |
| Interface | `app.py` | Gradio components, events, verification display |

---

## 5. Screenshots

<img width="1030" height="629" alt="Screenshot 2026-12-17 132335" src="https://github.com/user-attachments/assets/1cca8319-f3b8-450d-bdac-6b7a9f5d47c9" />

<img width="593" height="630" alt="image" src="https://github.com/user-attachments/assets/0519b6b2-d0a8-481d-a321-d2901afded74" />

<img width="794" height="640" alt="image" src="https://github.com/user-attachments/assets/8c9ae03c-eeb0-45ab-9b2b-24ef0ffbddd2" />

<img width="912" height="406" alt="image" src="https://github.com/user-attachments/assets/a3d60001-fec6-4967-bec5-1fa7ee07d5ba" />

<img width="585" height="585" alt="image" src="https://github.com/user-attachments/assets/d5c91b78-3d17-403d-b4fe-04d38b690959" />

<img width="607" height="433" alt="image" src="https://github.com/user-attachments/assets/c706ed65-b790-483c-9c0f-70eb3e5d0ad2" />



### Kannada interface
<img width="850" height="632" alt="image" src="https://github.com/user-attachments/assets/073e33a0-64d9-406d-a61d-c0d00089deef" />

<img width="895" height="583" alt="image" src="https://github.com/user-attachments/assets/cad62739-0e50-4bf1-b755-73f97be32105" />

<img width="966" height="633" alt="image" src="https://github.com/user-attachments/assets/f7493d3a-d759-43eb-91a8-b71692bb9ac8" />

<img width="873" height="642" alt="image" src="https://github.com/user-attachments/assets/49559aaf-3a3e-404f-a8d6-a61ef6261988" />

_The same interface after switching the language dropdown to Kannada._

---

## 6. Project structure

```
DocuGuide/
├── app.py                      # Gradio web interface (entry point)
├── chatbot.py                  # Answers questions from services.json
├── nlp.py                      # Normalization, entity and intent recognition
├── data_manager.py             # Load and look up service records
├── i18n.py                     # English / Kannada UI strings
├── service_finder.py           # Purpose-based "Which service do I need?" tab
├── scraper.py                  # Conservative requests/BeautifulSoup scraper
├── convert_all_services.py     # Raw text files -> data/services.json
├── convert_to_json.py          # Single-service (Income) converter
├── validate_json.py            # Checks required fields in services.json
├── test_popup.py               # Playwright extractor: Income Certificate
├── test_caste.py               # Playwright extractor: Caste Certificate
├── test_residence.py           # Playwright extractor: Residence Certificate
├── test_birth.py               # Playwright extractor: Birth Certificate
├── test_i18n.py                # Standalone checks for i18n.py
├── popup_debug.html / .txt     # Captured pop-up used while building the parser
├── requirements.txt
├── MEMBER4_GUIDE.md            # Beginner guide to the UI code
├── data/
│   ├── services.json           # The main dataset
│   ├── purposes.json           # Purpose -> certificate suggestions
│   └── *.txt                   # Raw extracted pop-up text per service
├── tests/
│   ├── test_app.py
│   ├── test_chatbot.py
│   ├── test_data_manager.py
│   └── test_service_finder.py
└── docs/
    └── screenshots/            # Add your screenshots here
```

> The `test_popup.py`, `test_caste.py`, `test_residence.py` and `test_birth.py` files in the root are **interactive scraping scripts**, not automated tests. Run automated tests only with `python -m pytest tests`.

---

## 7. Data model

Each entry in `data/services.json` is one service:

| Field | Type | Meaning |
|---|---|---|
| `service_name` | string | Exact service title (for example `Income Certificate`) |
| `department` | string | Responsible department (currently blank) |
| `portal` | string | Source portal (`Seva Sindhu`) |
| `service_description` | string | Short description from the portal |
| `eligibility` | string | Who can apply |
| `required_documents` | list of strings | Supporting documents (`["NA"]` means none named) |
| `application_fee` | string | Fee text, for example `Rs.40` |
| `service_charge` | string | Service charge text |
| `processing_time` | string | Delivery time in days, or text such as `Immediate` |
| `application_procedure` | list of strings | Ordered steps |
| `official_link` | string | Official portal entry point (`.gov.in`) |
| `source_url` | string | Page that supports the facts (`.gov.in`) |
| `last_verified` | string | `YYYY-MM-DD` date a person checked the record |
| `raw_text` | string | Original extracted text, kept for traceability |

`data/purposes.json` maps a purpose to a list of service names, for example `scholarship` to Income, Caste and Residence certificates. These are **general suggestions, not official requirements**.

---

## 8. How it works

### 8.1 Data collection

1. A Playwright script opens the Seva Sindhu *Departments & Services* page in a visible browser.
2. The user navigates to the page and presses ENTER (no login, CAPTCHA or form automation).
3. The script clicks the service link (`servdetails(<id>)`), waits for the pop-up and saves its text to `data/<service>.txt`.
4. `convert_all_services.py` splits each text file into sections using regular expressions and writes or updates `data/services.json`.
5. `validate_json.py` reports missing or empty fields.

### 8.2 Natural language processing (`nlp.py`)

The NLP layer is local and rule-based:

- **Normalization:** lowercase, remove punctuation, collapse whitespace.
- **Service entities:** match full names and aliases such as "income cert" on token boundaries (no whole-sentence fuzzy matching).
- **Unsupported certificates:** detect names like "Marriage Certificate" so they are never confused with a supported one.
- **Ambiguity:** if two supported services are mentioned, ask the user which one they mean.
- **Document entities:** aliases such as "ration card" map to the dataset's "Rationcard", and "voter id" to "Epic".
- **Intents:** documents, eligibility, application fee, service charge, processing time, procedure, official link, overview, acknowledgement, feasibility and document check.

### 8.3 Chatbot (`chatbot.py`)

- Picks the service from the message, then the selected service, then earlier chat history.
- Returns the field that matches the detected intent, formatted as text.
- Says when a value is missing or `NA`; never invents facts.
- Appends the source and either the check date or a reminder that the record is not verified.

### 8.4 Interface (`app.py`)

- **Search** uses prefix and similarity matching (ratio of 0.8 or higher for words of four letters or more).
- **Verification** requires a valid ISO date that is not in the future plus a `.gov.in` `source_url`.
- **Fees and processing time** are shown only for verified records (controlled by `SHOW_UNVERIFIED_FEES`).
- **Language switch** relabels every component and re-renders the open service in the chosen language.
- **State:** `gr.State` remembers the selected service so the chatbot can answer follow-ups.

### 8.4 Service Finder (`service_finder.py`)

Free text takes precedence over the selected purpose. Keywords map text to purposes, and purposes map to services through `purposes.json`. For Kannada, the text is translated to English first and results are translated back for display (results are cached).

---

## 9. Tech stack

| Area | Technology |
|---|---|
| Language | Python 3.12 |
| Web UI | Gradio 6 |
| Scraping | Playwright (primary), `requests` and BeautifulSoup (starter scraper) |
| NLP | Custom rule-based logic (`re`, `difflib`) |
| Translation | `deep-translator` (Google Translate) for dynamic Kannada text |
| Data storage | JSON files |
| Testing | pytest, unittest |
| Other dependencies | pandas, scikit-learn, rapidfuzz (listed in `requirements.txt`) |

---

## 10. Setup and running

### Windows (PowerShell, VS Code)

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

If PowerShell blocks activation, run this first and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open the address printed in the terminal (usually <http://127.0.0.1:7860>). Press **Ctrl+C** to stop.

### Optional: refresh the dataset

```powershell
pip install playwright
python -m playwright install chromium

python test_popup.py            # then test_caste.py, test_residence.py, test_birth.py
python convert_all_services.py  # rebuild data/services.json from the text files
python validate_json.py         # check required fields
```

> `convert_all_services.py` creates records with an empty `last_verified`. Set the date and `source_url` only after a person has checked the record.

---

## 11. Testing

```powershell
pip install pytest
python -m pytest tests -v        # app, chatbot, data manager, service finder
python test_i18n.py              # translation key and placeholder checks
```

What the tests cover:

| Test file | Covers |
|---|---|
| `tests/test_app.py` | Search and typo tolerance, verification rules, official-link validation, `NA` documents, missing fields, broken JSON, chat history handling |
| `tests/test_chatbot.py` | Service recognition, JSON-grounded answers, unsupported or ambiguous certificates, acknowledgement and `NA` handling |
| `tests/test_data_manager.py` | Dataset loading and fuzzy lookup |
| `tests/test_service_finder.py` | Purpose matching, free text precedence, no guessing for unknown purposes |
| `test_i18n.py` | Matching keys and placeholders in English and Kannada, no empty Kannada text, no forbidden imports |

---

## 12. Data collection workflow

1. Open the official portal manually and record the exact service name and page URL.
2. Check the portal's terms, robots instructions and whether automated access is permitted.
3. Test on public pages only, at a slow request rate.
4. If a page is JavaScript-rendered, use DevTools to understand it, then use Playwright where permitted.
5. Do **not** bypass CAPTCHA, OTP, login, access controls, rate limits or payment flows. Do not automate citizen login or form submission.
6. If automated extraction is blocked, collect the public information manually and record the source URL and verification date.
7. Cross-check every requirement, fee and processing time against an official source. Use blank or "To be verified" rather than guessing.

`scraper.py` additionally enforces a host allowlist, a delay between requests and an identifying user agent.

---

## 13. Data quality and verification rules

- Keep the portal's exact title in `service_name`.
- Put the page that supports the facts in `source_url` (must be a `.gov.in` host to count as verified).
- `official_link` should lead to the official service page or portal entry point.
- Set `last_verified` (`YYYY-MM-DD`) only after really checking the record.
- A record is **verified** only if both `last_verified` and a `.gov.in` `source_url` are valid.
- Never store Aadhaar numbers, phone numbers, application IDs, OTPs or other citizen data.

---

## 14. Error handling

| Problem | What the user sees |
|---|---|
| `services.json` is broken, missing or empty | A warning message; the app still opens |
| Search finds nothing | A message listing available services; old details are cleared |
| A field is empty | "Not available in the current dataset." |
| Chatbot code raises an error | A polite apology in the chat |
| Unknown or unsupported certificate | A clear "not in the dataset" reply listing supported services |
| Server cannot start | A hint printed in the terminal |

---

## 15. Privacy and responsible use

- Service information comes from the local JSON file; the chatbot does not use general internet knowledge.
- Users are told not to type Aadhaar numbers, passwords, OTPs or personal details.
- Document checklist ticks are not stored or transmitted.
- In **Kannada mode**, the Service Finder and translated card text are sent to Google Translate through `deep-translator`. Avoid entering personal information there.
- Suggestions in the Service Finder are general and do not replace the requirements of a specific scholarship, employer, bank or scheme.

---

## 16. Limitations and future work

**Current limitations**

- Only four services are covered.
- Source data and chatbot answers are in English; the Kannada UI translates labels and (in Service Finder) card text, but not chatbot answers.
- The `department` field is empty for all records.
- Some Seva Sindhu step text contains spelling quirks from the source (for example "recommandations").
- The NLP layer is rule-based and recognises a fixed set of intents and aliases.
- Verification is manual; the dataset must be re-checked when the portal changes.

**Future work**

- Add more departments and services, and fill in the `department` field.
- Translate chatbot answers and service data into Kannada.
- Automate change detection to flag stale records.
- Add voice input, a mobile-friendly layout review and accessibility testing.
- Replace rule-based intent detection with a small trained classifier or retrieval model while keeping answers grounded in the dataset.

---

## Acknowledgements

Public service information is sourced from the Government of Karnataka's [Seva Sindhu](https://sevasindhu.karnataka.gov.in/) portal. Built with [Gradio](https://www.gradio.app/) and [Playwright](https://playwright.dev/).
