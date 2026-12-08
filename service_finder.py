import json
from pathlib import Path
import gradio as gr
from rapidfuzz import fuzz
BASE_DIR = Path(__file__).parent
SERVICES_FILE = BASE_DIR / "data" / "services.json"
PURPOSES_FILE = BASE_DIR / "data" / "purposes.json"
# Label shown to the user -> key used in purposes.json
PURPOSE_CHOICES = {
 "Scholarship": "scholarship",
 "College admission": "admission",
 "Government job": "government job",
 "Bank loan": "bank loan",
 "Farming": "farming",
 "Other (show all services)": "other",
}
def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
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
    return [s for s in all_services if s["service_name"] in wanted]
def match_text(text):
    text = text.lower()
    found = []
    for key, words in KEYWORDS.items():
        if max(fuzz.partial_ratio(w, text) for w in words) >= 85:
            found.append(key)
    return found
def show_time(value):
    value = str(value)
    return value + " days" if value.isdigit() else value
def cards_markdown(services):
    parts = []
    for s in services:
        parts.append(
            f"### {s['service_name']}\n"
            f"{s['service_description']}\n\n"
            f"**Fee:** {s['application_fee']} | "
            f"**Time:** {show_time(s['processing_time'])}\n\n---"
           )
    return "\n".join(parts)
def details_markdown(name):
    for s in load_json(SERVICES_FILE):
        if s["service_name"]            == name:
            docs = [d for d in s["required_documents"] if d.strip().upper() != "    NA"]
            docs_text = "\n".join(f"- {d}" for d in docs) or "- No documents listed"
            steps = "\n".join(f"{i}. {p}" for i, p in enumerate(s["application_procedure"    ], 1))
            return (
                f"## {s['service_name']}\n"
                f"**Eligibility:** {s['eligibility']}\n\n"
                f"**Required documents:**\n{docs_text}\n\n"
                f"**Fee:** {s['application_fee']} | "
                f"**Processing time:** {show_time(s['processing_time'])}\n\n"
                f"**Procedure:**\n{steps}\n\n"
                f"[Open official portal]({s['official_link']}) \n"
                f"Source: {s['source_url']} (last verified {s['last_verified']})"
            )
    return "Service not found."
def build_service_finder_tab():
    gr.Markdown("### Not sure which certificate you need?\n"
                "Tell us why you need it and we will suggest the right services.")
    purpose = gr.Radio(list(PURPOSE_CHOICES.keys()), label="I need a certificate for")
    free_text = gr.Textbox(label="...or describe it in your own words (optional)",placeholder="e.g. I want to study abroad")
    find_btn = gr.Button("Find my services", variant="primary")
    cards = gr.Markdown()
    picker = gr.Radio([], label="Click a service to see full details", visible=False)
    details = gr.Markdown()
    def on_find(purpose_label, text):
        if purpose_label:
            keys = [PURPOSE_CHOICES[purpose_label]]
        elif text and text.strip():
            keys = match_text(text)
        else:
            keys =[]
        services = get_services(keys) if keys else []
        if not services:
            return ("Please pick a purpose, or describe what you need.",gr.update(choices=[], visible=False),"")
        names = [s["service_name"] for s in services]
        return (cards_markdown(services),gr.update(choices=names, value=None, visible=True   ), "")
    find_btn.click(on_find, [purpose, free_text], [cards, picker, details])
    picker.change(lambda n: details_markdown(n) if n else "", picker, details)
if __name__ == "__main__":
    with gr.Blocks(title="Service Finder test") as demo:
        build_service_finder_tab()
    demo.launch()