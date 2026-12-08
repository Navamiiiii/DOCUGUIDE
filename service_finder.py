"""Purpose-based suggestions from DocuGuide's local certificate dataset.

Purpose-to-service mappings are general, non-official suggestions. They do not
replace the requirements of a specific scholarship, employer, bank, or scheme.
"""

import json
import re
from pathlib import Path

import gradio as gr

BASE_DIR = Path(__file__).parent
SERVICES_FILE = BASE_DIR / "data" / "services.json"
PURPOSES_FILE = BASE_DIR / "data" / "purposes.json"

# Labels shown to users map to keys in purposes.json.
PURPOSE_CHOICES = {
    "Scholarship": "scholarship",
    "College admission": "admission",
    "Government job": "government job",
    "Bank loan": "bank loan",
    "Farming": "farming",
    "Other (show all services)": "other",
}

# Explicit phrases only: the finder must ask the user when it cannot confidently
# associate their description with one of these supported purposes.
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


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def normalize_text(text):
    """Normalize punctuation and spacing for simple phrase matching."""
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", (text or "").lower())).strip()


def match_text(text):
    """Return purpose keys explicitly mentioned in a free-text description."""
    normalized = f" {normalize_text(text)} "
    if not normalized.strip():
        return []

    found = []
    for key, phrases in KEYWORDS.items():
        if any(f" {normalize_text(phrase)} " in normalized for phrase in phrases):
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
    return [service for service in all_services if service.get("service_name") in wanted]


def find_services(purpose_label=None, text=""):
    """Resolve either free text or a selected purpose without guessing."""
    description = (text or "").strip()
    if description:
        purpose_keys = match_text(description)
        if not purpose_keys:
            return [], (
                "I couldn't match that description to a purpose I recognize. "
                "Please choose a purpose from the list or describe it using "
                "terms such as scholarship, college admission, government job, "
                "bank loan, or farming."
            )
    elif purpose_label in PURPOSE_CHOICES:
        purpose_keys = [PURPOSE_CHOICES[purpose_label]]
    else:
        return [], "Please choose a purpose or describe what you need."

    services = get_services(purpose_keys)
    if not services:
        return [], "No matching services are listed in the local dataset."
    return services, ""


def show_time(value):
    value = str(value)
    return f"{value} days" if value.isdigit() else value


def cards_markdown(services):
    parts = []
    for service in services:
        parts.append(
            f"### {service['service_name']}\n"
            f"{service['service_description']}\n\n"
            f"**Fee:** {service['application_fee']} | "
            f"**Time:** {show_time(service['processing_time'])}\n\n---"
        )
    return "\n".join(parts)


def details_markdown(name):
    for service in load_json(SERVICES_FILE):
        if service.get("service_name") != name:
            continue

        documents = [
            str(document).strip()
            for document in service.get("required_documents", [])
            if str(document).strip().upper() not in {"", "NA", "N/A", "NONE"}
        ]
        docs_text = "\n".join(f"- {document}" for document in documents) or "- No documents listed"
        steps = "\n".join(
            f"{index}. {step}"
            for index, step in enumerate(service.get("application_procedure", []), 1)
        ) or "No procedure is listed."
        return (
            f"## {service['service_name']}\n"
            f"**Eligibility:** {service.get('eligibility', 'Not listed')}\n\n"
            f"**Required documents:**\n{docs_text}\n\n"
            f"**Fee:** {service.get('application_fee', 'Not listed')} | "
            f"**Processing time:** {show_time(service.get('processing_time', 'Not listed'))}\n\n"
            f"**Procedure:**\n{steps}\n\n"
            f"[Open official portal]({service.get('official_link', '')})\n"
            f"Source: {service.get('source_url', 'Not listed')} "
            f"(last verified {service.get('last_verified', 'date not listed')})"
        )
    return "Service not found."


def build_service_finder_tab():
    gr.Markdown(
        "### Not sure which certificate you need?\n"
        "Choose a purpose or describe what you need to see possible services. "
        "These are general suggestions from a student project dataset, not "
        "official requirements. Confirm with the relevant scheme or authority "
        "and Seva Sindhu before applying."
    )
    purpose = gr.Radio(list(PURPOSE_CHOICES.keys()), label="I need a certificate for")
    free_text = gr.Textbox(
        label="...or describe it in your own words (optional)",
        placeholder="e.g. I need a scholarship",
    )
    find_btn = gr.Button("Find my services", variant="primary")
    cards = gr.Markdown()
    picker = gr.Radio([], label="Click a service to see full details", visible=False)
    details = gr.Markdown()

    def on_find(purpose_label, text):
        services, message = find_services(purpose_label, text)
        if not services:
            return message, gr.update(choices=[], visible=False), ""
        names = [service["service_name"] for service in services]
        return cards_markdown(services), gr.update(choices=names, value=None, visible=True), ""

    find_btn.click(on_find, [purpose, free_text], [cards, picker, details])
    picker.change(lambda name: details_markdown(name) if name else "", picker, details)


if __name__ == "__main__":
    with gr.Blocks(title="Service Finder test") as demo:
        build_service_finder_tab()
    demo.launch()
