"""DocuGuide web interface (Member 4: Gradio frontend)."""
import html
import re
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import urlparse
from service_finder import build_service_finder_tab
import gradio as gr

from chatbot import answer_question
from data_manager import list_services
from i18n import DEFAULT_LANG, LANG_CHOICES, t
from nlp import parse_query

# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------
SHOW_UNVERIFIED_FEES = False
GENERIC_WORDS = {"certificate", "certificates", "cert", "service", "services"}
EMPTY_VALUES = {"", "na", "n/a", "none", "null", "to be verified"}
FEE_KEYS = ("application_fee", "service_charge", "processing_time")
EXAMPLE_QUESTIONS = (
    "What documents are needed for {}?",
    "How long does {} take?",
    "What is the fee for {}?",
    "How do I apply for {}?",
)
# Number of detail panels produced by show_service (status ... official link).
DETAIL_PANELS = 7

CSS = """
.gradio-container {
    width: 100% !important;
    max-width: min(1050px, 100%) !important;
    margin: 0 auto !important;
}
#banner { background: #0b3d6e; border-bottom: 5px solid #e8a317; border-radius: 8px; padding: 22px 24px; }
#banner h1 { color: #ffffff !important; margin: 0 0 4px 0; font-size: 2rem; }
#banner p { color: #e6eef8 !important; margin: 0; }
.card { border: 1px solid var(--border-color-primary) !important; border-top: 3px solid #e8a317 !important; background: var(--block-background-fill) !important; border-radius: 8px !important; padding: 16px !important; gap: 12px !important; }
.card .block { background: transparent !important; }
#checklist { padding: 0 !important; border: none !important; }
#checklist .wrap { flex-direction: column; align-items: stretch; }
.apply-link { display: inline-block; background: #e8a317; color: #10233a !important; font-weight: 700; padding: 10px 18px; border-radius: 6px; text-decoration: none !important; }
"""

DARK_MODE = """
<script>
const url = new URL(window.location.href);
if (!url.searchParams.has("__theme")) {
    url.searchParams.set("__theme", "dark");
    window.location.replace(url);
}
</script>
"""


# --------------------------------------------------------------------------
# Data helpers
# --------------------------------------------------------------------------
def load_services(lang=DEFAULT_LANG):
    """Return (services, error_message)."""
    try:
        services = list_services()
    except (ValueError, OSError) as error:
        print(f"Data error: {error}")
        return [], t("data_error", lang)
    if not services:
        return [], t("no_services", lang)
    return services, ""


def service_names(services):
    return [str(item["service_name"]) for item in services]


def find_record(name, services):
    for item in services:
        if str(item["service_name"]) == name:
            return item
    return None


# --------------------------------------------------------------------------
# Search
# --------------------------------------------------------------------------
def _words(text):
    return re.findall(r"[a-z0-9]+", str(text or "").lower())


def _word_matches(typed, actual):
    if actual.startswith(typed):
        return True
    return len(typed) >= 4 and SequenceMatcher(None, typed, actual).ratio() >= 0.8


def search_services(query, services):
    """Return service names where every meaningful typed word matches."""
    names = service_names(services)
    important = [word for word in _words(query) if word not in GENERIC_WORDS]
    if not important:
        return names
    return [
        name for name in names
        if all(any(_word_matches(word, actual) for actual in _words(name))
               for word in important)
    ]


# --------------------------------------------------------------------------
# Validation and text cleaning
# --------------------------------------------------------------------------
def official_url(value):
    """Return the URL only if it is a clean http(s) link on a .gov.in host."""
    text = str(value or "").strip()
    if not text or any(ch.isspace() or ch in '<>()"' for ch in text):
        return None
    try:
        parts = urlparse(text)
        host = (parts.hostname or "").lower()
    except ValueError:
        return None
    if parts.scheme in ("http", "https") and host.endswith(".gov.in"):
        return text
    return None


def is_verified(record):
    try:
        checked = date.fromisoformat(str(record.get("last_verified") or "").strip())
    except ValueError:
        return False
    return checked <= date.today() and official_url(record.get("source_url")) is not None


def safe_text(value):
    """Collapse whitespace and escape Markdown/HTML special characters."""
    text = " ".join(str(value).split())
    return re.sub(r"([\\`*_\[\]<>#|])", r"\\\1", text)


def clean_value(value):
    text = str(value if value is not None else "").strip()
    return None if text.lower() in EMPTY_VALUES else text


def clean_list(value):
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        return []
    return [text for text in (clean_value(item) for item in value) if text]


# --------------------------------------------------------------------------
# Rendering of the service detail panels
# --------------------------------------------------------------------------
def status_markdown(record, lang=DEFAULT_LANG):
    name = safe_text(record["service_name"])
    description = clean_value(record.get("service_description"))
    lines = [f"## {name}"]
    if description and description != str(record["service_name"]):
        lines.append(safe_text(description))
    if is_verified(record):
        lines.append(t("verified", lang, date=record["last_verified"],
                       url=official_url(record["source_url"])))
    else:
        lines.append(t("unverified", lang))
    return "\n\n".join(lines)


def eligibility_markdown(record, lang=DEFAULT_LANG):
    value = clean_value(record.get("eligibility"))
    body = safe_text(value) if value else t("not_available", lang)
    return f"### {t('eligibility', lang)}\n\n{body}"


def documents_view(record, lang=DEFAULT_LANG):
    """Return (heading markdown, list of document names for the checklist)."""
    documents = clean_list(record.get("required_documents"))
    if documents:
        note = t("checklist_note", lang)
    elif record.get("required_documents") == ["NA"]:
        note = t("documents_na", lang)
    else:
        note = t("not_available", lang)
    return f"### {t('required_documents', lang)}\n\n{note}", documents


def procedure_markdown(record, lang=DEFAULT_LANG):
    steps = clean_list(record.get("application_procedure"))
    heading = f"### {t('application_procedure', lang)}\n\n"
    if not steps:
        return heading + t("not_available", lang)
    return heading + "\n".join(f"{i}. {safe_text(step)}" for i, step in enumerate(steps, 1))


def fees_markdown(record, lang=DEFAULT_LANG):
    show_values = is_verified(record) or SHOW_UNVERIFIED_FEES
    rows = []
    hidden = False
    for key in FEE_KEYS:
        value = clean_value(record.get(key))
        if value is None:
            shown = t("not_available", lang)
        elif not show_values:
            shown = t("awaiting_verification", lang)
            hidden = True
        else:
            if key == "processing_time" and value.isdigit():
                value = t("days", lang, value=value)
            shown = safe_text(value)
        rows.append(f"| **{t(key, lang)}** | {shown} |")
    text = (f"### {t('fees_heading', lang)}\n\n"
            f"| {t('item', lang)} | {t('details', lang)} |\n"
            "|---|---|\n" + "\n".join(rows))
    if hidden:
        text += "\n\n" + t("fees_note", lang)
    return text


def link_html(record, lang=DEFAULT_LANG):
    link = official_url(record.get("official_link"))
    if link is None:
        body = f"<p>{html.escape(t('not_available', lang))}</p>"
    else:
        body = (f'<a class="apply-link" href="{html.escape(link, quote=True)}" '
                'target="_blank" rel="noopener noreferrer">'
                f"{html.escape(t('open_official', lang))}</a>")
    return f"<h3>{html.escape(t('official_link', lang))}</h3>{body}"


def banner_html(lang=DEFAULT_LANG):
    return (f'<div id="banner"><h1>{html.escape(t("app_title", lang))}</h1>'
            f'<p>{html.escape(t("app_description", lang))}</p></div>')


# --------------------------------------------------------------------------
# Event handlers
# --------------------------------------------------------------------------
def show_service(name, lang=DEFAULT_LANG, checked=None):
    """Return the detail panels, the details-area visibility and the service name.

    Output order: DETAIL_PANELS panels, details_area update, selected service.
    """
    services, error = load_services(lang)
    record = find_record(name, services) if name else None
    if record is None:
        return (error or t("choose_service", lang), "", "",
                gr.update(choices=[], value=[], visible=False), "", "", "",
                gr.update(visible=False), None)
    heading, documents = documents_view(record, lang)
    kept = [doc for doc in (checked or []) if doc in documents]
    return (status_markdown(record, lang),
            eligibility_markdown(record, lang),
            heading,
            gr.update(choices=documents, value=kept, visible=bool(documents)),
            procedure_markdown(record, lang),
            fees_markdown(record, lang),
            link_html(record, lang),
            gr.update(visible=True),
            name)


def run_search(query, lang=DEFAULT_LANG):
    """Return (dropdown update, status message) for a search query."""
    services, error = load_services(lang)
    if error:
        return gr.update(choices=[], value=None), error
    matches = search_services(query, services)
    if not matches:
        available = ", ".join(safe_text(name) for name in service_names(services))
        return (gr.update(choices=service_names(services), value=None),
                t("search_none", lang, available=available))
    if not _words(query):
        return gr.update(choices=matches, value=None), t("search_all", lang)
    if len(matches) == 1:
        return gr.update(choices=matches, value=matches[0]), t("search_one", lang)
    return gr.update(choices=matches, value=None), t("search_many", lang, count=len(matches))


def plain_history(history):
    """Flatten list-style message content into plain strings."""
    cleaned = []
    for turn in history or []:
        if isinstance(turn, dict) and isinstance(turn.get("content"), list):
            text = " ".join(str(part.get("text", ""))
                            for part in turn["content"] if isinstance(part, dict))
            turn = {"role": turn.get("role"), "content": text}
        cleaned.append(turn)
    return cleaned


def _service_from_history(history):
    """Most recent service named by the user, or None if unclear/unsupported."""
    for turn in reversed(history):
        if not (isinstance(turn, dict) and turn.get("role") == "user"):
            continue
        prior = parse_query(str(turn.get("content") or ""))
        if prior.unsupported_service or prior.ambiguous_services:
            return None
        if prior.service_name:
            return prior.service_name
    return None


def respond(message, history, selected_service, lang=DEFAULT_LANG):
    """Route a chat message and return (answer, active service)."""
    try:
        history = plain_history(history)
        parsed = parse_query(message)
        if parsed.unsupported_service or parsed.ambiguous_services:
            active_service = None
        else:
            active_service = (parsed.service_name or selected_service
                              or _service_from_history(history))
        answer = answer_question(message, history, context_service=active_service)
    except Exception as error:  # keep the UI alive whatever the backend does
        print(f"Chatbot error: {error!r}")
        return t("chat_error", lang), selected_service
    return answer, active_service


# --------------------------------------------------------------------------
# UI
# --------------------------------------------------------------------------
def build_app():
    services, load_error = load_services()
    names = service_names(services)
    covered_names = ", ".join(safe_text(name) for name in names)

    with gr.Blocks(title="DocuGuide") as demo:
        language = gr.Dropdown(choices=LANG_CHOICES, value=DEFAULT_LANG,
                               label=t("language"), interactive=True)
        banner = gr.HTML(banner_html())
        load_message = gr.Markdown(load_error, visible=bool(load_error))
        selected_service = gr.State(value=None)

        with gr.Tabs() as tabs:
            # ---- Home ----
            with gr.Tab(t("tab_home"), id="home") as home_tab:
                about = gr.Markdown(t("about"))
                covered = gr.Markdown(t("covered", names=covered_names), visible=bool(names))
                with gr.Row():
                    go_services = gr.Button(t("find_service"), variant="primary")
                    go_chat = gr.Button(t("ask_docuguide"))

            # ---- Services ----
            with gr.Tab(t("tab_services"), id="services") as services_tab:
                data_note = gr.Markdown(t("data_note"))
                with gr.Row(equal_height=True):
                    search_box = gr.Textbox(label=t("search_label"),
                                            placeholder=t("search_placeholder"), scale=4)
                    search_button = gr.Button(t("search_button"), variant="primary", scale=1)
                search_status = gr.Markdown()
                dropdown = gr.Dropdown(label=t("select_service"), choices=names, value=None)
                status_box = gr.Markdown(t("choose_service"))
                with gr.Column(visible=False) as details_area:
                    with gr.Row(equal_height=True):
                        with gr.Column(min_width=300, elem_classes="card"):
                            eligibility_box = gr.Markdown()
                        with gr.Column(min_width=300, elem_classes="card"):
                            fees_box = gr.Markdown()
                    with gr.Row(equal_height=True):
                        with gr.Column(min_width=300, elem_classes="card"):
                            documents_heading = gr.Markdown()
                            checklist = gr.CheckboxGroup(choices=[], show_label=False,
                                                         visible=False, interactive=True,
                                                         elem_id="checklist")
                        with gr.Column(min_width=300, elem_classes="card"):
                            procedure_box = gr.Markdown()
                    with gr.Column(elem_classes="card"):
                        link_box = gr.HTML()

            # ---- Chat ----
            with gr.Tab(t("tab_chat"), id="chat") as chat_tab:
                chat_intro = gr.Markdown(t("chat_intro"))
                chat_note = gr.Markdown(t("chat_note"))
                # Examples fill only the question field; they never reset
                # the language or the selected service.
                chat_language = gr.State(DEFAULT_LANG)
                examples = [[EXAMPLE_QUESTIONS[i % len(EXAMPLE_QUESTIONS)].format(name)]
                            for i, name in enumerate(names)]
                chat_display = gr.Chatbot(height=440, label=t("chat_assistant"),
                                          placeholder=t("chat_suggestion"))
                chat_input = gr.Textbox(placeholder=t("chat_placeholder"),
                                        show_label=False, submit_btn=True)
                gr.ChatInterface(fn=respond, chatbot=chat_display, textbox=chat_input,
                                 additional_inputs=[selected_service, chat_language],
                                 additional_outputs=[selected_service],
                                 cache_examples=False)
                if examples:
                    gr.Examples(examples=examples, inputs=chat_input, cache_examples=False)
            with gr.Tab("Which service do I need?"):
                build_service_finder_tab(language)

        # ---- Wiring: navigation ----
        go_services.click(lambda: gr.Tabs(selected="services"), outputs=tabs)
        go_chat.click(lambda: gr.Tabs(selected="chat"), outputs=tabs)

        # ---- Wiring: search and service details ----
        panels = [status_box, eligibility_box, documents_heading, checklist,
                  procedure_box, fees_box, link_box]
        detail_outputs = [*panels, details_area, selected_service]
        search_event = dict(fn=run_search, inputs=[search_box, language],
                            outputs=[dropdown, search_status])
        details_event = dict(fn=show_service, inputs=[dropdown, language],
                             outputs=detail_outputs)

        search_button.click(**search_event).then(**details_event)
        search_box.submit(**search_event).then(**details_event)
        # .input fires only on user changes, which avoids duplicate callbacks
        # after the search handler updates the dropdown programmatically.
        dropdown.input(**details_event)

        # ---- Wiring: language switch ----
        def change_language(lang, name, checked, query, previous_status):
            """Relabel the UI; keep checked documents, search text and chat context."""
            _, error = load_services(lang)
            panel_values = show_service(name, lang, checked)[:DETAIL_PANELS]
            message = run_search(query, lang)[1] if previous_status else ""
            return (
                banner_html(lang),
                gr.update(label=t("language", lang)),
                gr.update(value=error, visible=bool(error)),
                gr.update(label=t("tab_home", lang)),
                gr.update(label=t("tab_services", lang)),
                gr.update(label=t("tab_chat", lang)),
                t("about", lang),
                t("covered", lang, names=covered_names),
                t("find_service", lang),
                t("ask_docuguide", lang),
                t("data_note", lang),
                gr.update(label=t("search_label", lang),
                          placeholder=t("search_placeholder", lang)),
                t("search_button", lang),
                gr.update(label=t("select_service", lang)),
                message,
                t("chat_intro", lang),
                t("chat_note", lang),
                gr.update(label=t("chat_assistant", lang),
                          placeholder=t("chat_suggestion", lang)),
                gr.update(placeholder=t("chat_placeholder", lang)),
                lang,
                *panel_values,
            )

        language.input(
            change_language,
            inputs=[language, dropdown, checklist, search_box, search_status],
            outputs=[banner, language, load_message, home_tab, services_tab, chat_tab,
                     about, covered, go_services, go_chat, data_note, search_box,
                     search_button, dropdown, search_status, chat_intro, chat_note,
                     chat_display, chat_input, chat_language, *panels],
        )
    return demo


def main():
    print(f"Starting DocuGuide from: {Path(__file__).resolve().parent}")
    demo = build_app()
    try:
        demo.launch(theme=gr.themes.Soft(primary_hue="blue"), css=CSS, head=DARK_MODE)
    except OSError as error:
        print(f"Could not start the web server: {error}")
        print("Another copy may already be running. Stop it with Ctrl+C and try again.")


if __name__ == "__main__":
    main()