
"""
Purpose-based suggestions from DocuGuide's local certificate dataset.

Purpose-to-service mappings are general, non-official suggestions. They do not
replace the requirements of a specific scholarship, employer, bank, or scheme.
"""

import json
import re
from functools import lru_cache
from pathlib import Path

import gradio as gr
from deep_translator import GoogleTranslator

BASE_DIR = Path(__file__).parent
SERVICES_FILE = BASE_DIR / "data" / "services.json"
PURPOSES_FILE = BASE_DIR / "data" / "purposes.json"


PURPOSE_CHOICES = {
    "Scholarship": "scholarship",
    "College admission": "admission",
    "Government job": "government job",
    "Bank loan": "bank loan",
    "Farming": "farming",
    "Other (show all services)": "other",
}

PURPOSE_CHOICES_KN = {
    "ವಿದ್ಯಾರ್ಥಿವೇತನ": "scholarship",
    "ಕಾಲೇಜು ಪ್ರವೇಶ": "admission",
    "ಸರ್ಕಾರಿ ಉದ್ಯೋಗ": "government job",
    "ಬ್ಯಾಂಕ್ ಸಾಲ": "bank loan",
    "ಕೃಷಿ": "farming",
    "ಇತರೆ (ಎಲ್ಲಾ ಸೇವೆಗಳು)": "other",
}


UI_TEXT = {
    "en": {
        "title": "### Not sure which certificate you need?",
        "intro": (
            "Choose a purpose or describe what you need to see possible services. "
            "These are general suggestions from a student project dataset, not "
            "official requirements. Confirm with the relevant scheme or authority "
            "and Seva Sindhu before applying."
        ),
        "language": "Language",
        "purpose": "I need a certificate for",
        "description": "...or describe it in your own words (optional)",
        "placeholder": "e.g. I need a scholarship",
        "button": "Find my services",
        "picker": "Click a service to see full details",
        "eligibility": "Eligibility",
        "documents": "Required documents",
        "fee": "Fee",
        "time": "Processing time",
        "procedure": "Procedure",
        "official": "Open official portal",
        "source": "Source",
        "verified": "Last verified",
        "no_documents": "No documents listed",
        "no_procedure": "No procedure is listed.",
        "not_listed": "Not listed",
        "not_found": "Service not found.",
        "no_match": (
            "I couldn't match that description to a purpose I recognize. "
            "Please choose a purpose from the list or describe it using "
            "terms such as scholarship, college admission, government job, "
            "bank loan, or farming."
        ),
        "choose": "Please choose a purpose or describe what you need.",
        "no_services": "No matching services are listed in the local dataset.",
        "days": "days",
    },
    "kn": {
        "title": "### ನಿಮಗೆ ಯಾವ ಪ್ರಮಾಣಪತ್ರ ಬೇಕು ಎಂದು ಖಚಿತವಿಲ್ಲವೇ?",
        "intro": (
            "ಸಂಭವನೀಯ ಸೇವೆಗಳನ್ನು ನೋಡಲು ಉದ್ದೇಶವನ್ನು ಆಯ್ಕೆಮಾಡಿ ಅಥವಾ ನಿಮ್ಮ ಅಗತ್ಯವನ್ನು "
            "ವಿವರಿಸಿ. ಇವು ವಿದ್ಯಾರ್ಥಿ ಯೋಜನೆಯ ದತ್ತಾಂಶದಿಂದ ನೀಡಲಾದ ಸಾಮಾನ್ಯ ಸಲಹೆಗಳು "
            "ಮಾತ್ರ; ಅಧಿಕೃತ ಅವಶ್ಯಕತೆಗಳಲ್ಲ. ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ಮೊದಲು ಸಂಬಂಧಿತ ಪ್ರಾಧಿಕಾರ "
            "ಮತ್ತು ಸೇವಾ ಸಿಂಧು ಮೂಲಕ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ."
        ),
        "language": "ಭಾಷೆ",
        "purpose": "ನನಗೆ ಪ್ರಮಾಣಪತ್ರ ಬೇಕಾಗಿರುವ ಉದ್ದೇಶ",
        "description": "...ಅಥವಾ ನಿಮ್ಮ ಅಗತ್ಯವನ್ನು ವಿವರಿಸಿ (ಐಚ್ಛಿಕ)",
        "placeholder": "ಉದಾ. ನನಗೆ ವಿದ್ಯಾರ್ಥಿವೇತನ ಬೇಕು",
        "button": "ನನ್ನ ಸೇವೆಗಳನ್ನು ಹುಡುಕಿ",
        "picker": "ವಿವರಗಳನ್ನು ನೋಡಲು ಸೇವೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ",
        "eligibility": "ಅರ್ಹತೆ",
        "documents": "ಅಗತ್ಯವಿರುವ ದಾಖಲೆಗಳು",
        "fee": "ಶುಲ್ಕ",
        "time": "ಪ್ರಕ್ರಿಯೆ ಸಮಯ",
        "procedure": "ಅರ್ಜಿ ವಿಧಾನ",
        "official": "ಅಧಿಕೃತ ಪೋರ್ಟಲ್ ತೆರೆಯಿರಿ",
        "source": "ಮೂಲ",
        "verified": "ಕೊನೆಯದಾಗಿ ಪರಿಶೀಲಿಸಿದ ದಿನಾಂಕ",
        "no_documents": "ಯಾವುದೇ ದಾಖಲೆಗಳನ್ನು ಪಟ್ಟಿ ಮಾಡಲಾಗಿಲ್ಲ",
        "no_procedure": "ಯಾವುದೇ ಅರ್ಜಿ ವಿಧಾನವನ್ನು ಪಟ್ಟಿ ಮಾಡಲಾಗಿಲ್ಲ.",
        "not_listed": "ಪಟ್ಟಿ ಮಾಡಲಾಗಿಲ್ಲ",
        "not_found": "ಸೇವೆ ಕಂಡುಬಂದಿಲ್ಲ.",
        "no_match": (
            "ನೀವು ನೀಡಿದ ವಿವರಣೆಗೆ ಹೊಂದುವ ಉದ್ದೇಶವನ್ನು ಗುರುತಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. "
            "ದಯವಿಟ್ಟು ಪಟ್ಟಿಯಿಂದ ಉದ್ದೇಶವನ್ನು ಆಯ್ಕೆಮಾಡಿ ಅಥವಾ ವಿದ್ಯಾರ್ಥಿವೇತನ, "
            "ಕಾಲೇಜು ಪ್ರವೇಶ, ಸರ್ಕಾರಿ ಉದ್ಯೋಗ, ಬ್ಯಾಂಕ್ ಸಾಲ ಅಥವಾ ಕೃಷಿಯಂತಹ "
            "ಪದಗಳನ್ನು ಬಳಸಿ ವಿವರಿಸಿ."
        ),
        "choose": "ದಯವಿಟ್ಟು ಉದ್ದೇಶವನ್ನು ಆಯ್ಕೆಮಾಡಿ ಅಥವಾ ನಿಮ್ಮ ಅಗತ್ಯವನ್ನು ವಿವರಿಸಿ.",
        "no_services": "ಸ್ಥಳೀಯ ದತ್ತಾಂಶದಲ್ಲಿ ಹೊಂದಾಣಿಕೆಯ ಸೇವೆಗಳು ಲಭ್ಯವಿಲ್ಲ.",
        "days": "ದಿನಗಳು",
    },
}


KEYWORDS = {
    "scholarship": (
        "scholarship", "scholarships", "student grant", "education grant",
        "financial aid", "tuition support", "fee concession",
        "study abroad", "study overseas",
    ),
    "admission": (
        "college admission", "university admission", "school admission",
        "college", "university", "higher education", "enrollment",
        "enrolment", "admission", "study abroad", "study overseas",
    ),
    "government job": (
        "government job", "government jobs", "govt job", "public sector job",
        "government employment", "civil service", "government recruitment",
    ),
    "bank loan": (
        "bank loan", "bank loans", "loan", "loans", "bank credit",
        "personal loan", "education loan",
    ),
    "farming": (
        "farming", "farmer", "farmers", "agriculture", "agricultural",
        "crop", "cultivation",
    ),
}


@lru_cache(maxsize=512)
def translate_text(text, target):
    if not text:
        return ""

    try:
        return GoogleTranslator(
            source="auto",
            target=target
        ).translate(str(text))

    except Exception as error:
        print("Translation error:", error)
        return str(text)


def display_text(text, lang):
    if lang == "kn":
        return translate_text(str(text), "kn")
    return str(text)


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def normalize_text(text):
    """Normalize punctuation and spacing for simple phrase matching."""
    return re.sub(
        r"\s+",
        " ",
        re.sub(r"[^a-z0-9]+", " ", (text or "").lower())
    ).strip()


def match_text(text):
    """Return purpose keys explicitly mentioned in a free-text description."""
    normalized = f" {normalize_text(text)} "

    if not normalized.strip():
        return []

    found = []

    for key, phrases in KEYWORDS.items():
        if any(
            f" {normalize_text(phrase)} " in normalized
            for phrase in phrases
        ):
            found.append(key)

    return found


def get_services(purpose_keys):
    all_services = load_json(SERVICES_FILE)
    purposes = load_json(PURPOSES_FILE)

    wanted = []

    for key in purpose_keys:
        if key == "other":
            return all_services

        for name in purposes.get(key, []):
            if name not in wanted:
                wanted.append(name)

    return [
        service for service in all_services
        if service.get("service_name") in wanted
    ]


def find_services(purpose_key=None, text="", lang="en"):
    """Resolve free text or a selected purpose without guessing."""

    description = (text or "").strip()

    if description:
        if lang == "kn":
            description = translate_text(description, "en")

        purpose_keys = match_text(description)

        if not purpose_keys:
            return [], UI_TEXT[lang]["no_match"]

    elif purpose_key in PURPOSE_CHOICES.values():
        purpose_keys = [purpose_key]

    else:
        return [], UI_TEXT[lang]["choose"]

    services = get_services(purpose_keys)

    if not services:
        return [], UI_TEXT[lang]["no_services"]

    return services, ""


def show_time(value, lang="en"):
    value = str(value)

    if value.isdigit():
        return f"{value} {UI_TEXT[lang]['days']}"

    return display_text(value, lang)


def cards_markdown(services, lang="en"):
    labels = UI_TEXT[lang]
    parts = []

    for service in services:
        name = display_text(service["service_name"], lang)
        description = display_text(service["service_description"], lang)
        fee = display_text(service["application_fee"], lang)
        processing_time = show_time(service["processing_time"], lang)

        parts.append(
            f"### {name}\n"
            f"{description}\n\n"
            f"**{labels['fee']}:** {fee} | "
            f"**{labels['time']}:** {processing_time}\n\n---"
        )

    return "\n".join(parts)


def details_markdown(name, lang="en"):
    labels = UI_TEXT[lang]

    for service in load_json(SERVICES_FILE):
        if service.get("service_name") != name:
            continue

        service_name = display_text(service["service_name"], lang)

        eligibility = display_text(
            service.get("eligibility", labels["not_listed"]), lang
        )

        documents = [
            display_text(str(document).strip(), lang)
            for document in service.get("required_documents", [])
            if str(document).strip().upper()
            not in {"", "NA", "N/A", "NONE"}
        ]

        docs_text = "\n".join(
            f"- {document}" for document in documents
        ) or f"- {labels['no_documents']}"

        procedure_items = service.get("application_procedure", [])

        steps = "\n".join(
            f"{index}. {display_text(step, lang)}"
            for index, step in enumerate(procedure_items, 1)
        ) or labels["no_procedure"]

        fee = display_text(
            service.get("application_fee", labels["not_listed"]), lang
        )

        processing_time = show_time(
            service.get("processing_time", labels["not_listed"]), lang
        )

        official_link = service.get("official_link", "")
        source_url = service.get("source_url", "Not listed")
        verified = service.get("last_verified", "date not listed")

        return (
            f"## {service_name}\n"
            f"**{labels['eligibility']}:** {eligibility}\n\n"
            f"**{labels['documents']}:**\n{docs_text}\n\n"
            f"**{labels['fee']}:** {fee} | "
            f"**{labels['time']}:** {processing_time}\n\n"
            f"**{labels['procedure']}:**\n{steps}\n\n"
            f"[{labels['official']}]({official_link})\n\n"
            f"{labels['source']}: {source_url}\n\n"
            f"{labels['verified']}: {verified}"
        )

    return labels["not_found"]


def build_service_finder_tab(language):

    title = gr.Markdown(UI_TEXT["en"]["title"])
    intro = gr.Markdown(UI_TEXT["en"]["intro"])

    purpose = gr.Radio(
        choices=[
            (label, key)
            for label, key in PURPOSE_CHOICES.items()
        ],
        label=UI_TEXT["en"]["purpose"],
    )

    free_text = gr.Textbox(
        label=UI_TEXT["en"]["description"],
        placeholder=UI_TEXT["en"]["placeholder"],
    )

    find_btn = gr.Button(
        UI_TEXT["en"]["button"],
        variant="primary",
    )

    cards = gr.Markdown()

    picker = gr.Radio(
        choices=[],
        label=UI_TEXT["en"]["picker"],
        visible=False,
    )

    details = gr.Markdown()

    def on_find(purpose_key, text, lang):
        services, message = find_services(
            purpose_key,
            text,
            lang,
        )

        if not services:
            return (
                message,
                gr.update(choices=[], value=None, visible=False),
                "",
            )

        choices = [
            (
                display_text(service["service_name"], lang),
                service["service_name"],
            )
            for service in services
        ]

        return (
            cards_markdown(services, lang),
            gr.update(choices=choices, value=None, visible=True),
            "",
        )

    def on_pick(name, lang):
        return details_markdown(name, lang) if name else ""

    def change_language(lang, current_purpose):
        purpose_options = (
            PURPOSE_CHOICES_KN if lang == "kn"
            else PURPOSE_CHOICES
        )

        choices = [
            (label, key)
            for label, key in purpose_options.items()
        ]

        return (
            UI_TEXT[lang]["title"],
            UI_TEXT[lang]["intro"],
            gr.update(
                choices=choices,
                value=current_purpose,
                label=UI_TEXT[lang]["purpose"],
            ),
            gr.update(
                label=UI_TEXT[lang]["description"],
                placeholder=UI_TEXT[lang]["placeholder"],
            ),
            UI_TEXT[lang]["button"],
            gr.update(
                choices=[],
                value=None,
                label=UI_TEXT[lang]["picker"],
                visible=False,
            ),
            "",
            "",
        )

    # Use the same global language dropdown from app.py.
    language.input(
        change_language,
        inputs=[language, purpose],
        outputs=[
            title,
            intro,
            purpose,
            free_text,
            find_btn,
            picker,
            cards,
            details,
        ],
    )

    find_btn.click(
        on_find,
        inputs=[purpose, free_text, language],
        outputs=[cards, picker, details],
    )

    picker.change(
        on_pick,
        inputs=[picker, language],
        outputs=details,
    )


# Standalone testing only.
if __name__ == "__main__":
    with gr.Blocks(title="Service Finder test") as demo:

        language = gr.Dropdown(
            choices=[
                ("English", "en"),
                ("ಕನ್ನಡ", "kn"),
            ],
            value="en",
            label="Language",
            interactive=True,
        )

        build_service_finder_tab(language)

    demo.launch()
