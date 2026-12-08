"""English and Kannada UI translations for DocuGuide (no app dependencies)."""

DEFAULT_LANG = "en"
LANG_CHOICES = [("English", "en"), ("ಕನ್ನಡ", "kn")]

# Keep both languages together so translation keys cannot drift apart.
_TRANSLATIONS = {
    "app_title": ("DocuGuide", "ಡಾಕ್ಯುಗೈಡ್"),
    "app_description": ("Find information about government services and required documents.", "ಸರ್ಕಾರಿ ಸೇವೆಗಳು ಮತ್ತು ಅಗತ್ಯ ದಾಖಲೆಗಳ ಬಗ್ಗೆ ಮಾಹಿತಿ ಪಡೆಯಿರಿ."),
    "language": ("Language", "ಭಾಷೆ"),
    "tab_home": ("Home", "ಮುಖಪುಟ"),
    "tab_services": ("Services", "ಸೇವೆಗಳು"),
    "tab_search": ("Search", "ಹುಡುಕಿ"),
    "tab_chat": ("Chatbot", "ಚಾಟ್‌ಬಾಟ್"),
    "select_service": ("Select a service", "ಸೇವೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ"),
    "search_label": ("Search services", "ಸೇವೆಗಳನ್ನು ಹುಡುಕಿ"),
    "search_placeholder": ("Enter a service name", "ಸೇವೆಯ ಹೆಸರನ್ನು ನಮೂದಿಸಿ"),
    "search_button": ("Search", "ಹುಡುಕಿ"),
    "search_none": ("No matching services found.", "ಹೊಂದಿಕೆಯಾಗುವ ಸೇವೆಗಳು ಕಂಡುಬಂದಿಲ್ಲ."),
    "search_one": ("1 matching service found.", "ಹೊಂದಿಕೆಯಾಗುವ 1 ಸೇವೆ ಕಂಡುಬಂದಿದೆ."),
    "search_many": ("{count} matching services found.", "ಹೊಂದಿಕೆಯಾಗುವ {count} ಸೇವೆಗಳು ಕಂಡುಬಂದಿವೆ."),
    "service_details": ("Service details", "ಸೇವೆಯ ವಿವರಗಳು"),
    "department": ("Department", "ಇಲಾಖೆ"),
    "portal": ("Portal", "ಪೋರ್ಟಲ್"),
    "eligibility": ("Eligibility", "ಅರ್ಹತೆ"),
    "required_documents": ("Required documents", "ಅಗತ್ಯ ದಾಖಲೆಗಳು"),
    "application_procedure": ("Application procedure", "ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ವಿಧಾನ"),
    "application_fee": ("Application fee", "ಅರ್ಜಿ ಶುಲ್ಕ"),
    "processing_time": ("Processing time", "ಅರ್ಜಿ ಸಂಸ್ಕರಣೆಯ ಅವಧಿ"),
    "official_link": ("Official application link", "ಅಧಿಕೃತ ಅರ್ಜಿ ಲಿಂಕ್"),
    "source_url": ("Information source", "ಮಾಹಿತಿಯ ಮೂಲ"),
    "last_verified": ("Last verified", "ಕೊನೆಯ ಪರಿಶೀಲನೆ"),
    "not_available": ("Information not available.", "ಮಾಹಿತಿ ಲಭ್ಯವಿಲ್ಲ."),
    "chat_label": ("Ask a question", "ಪ್ರಶ್ನೆ ಕೇಳಿ"),
    "chat_placeholder": ("Type your question here", "ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ಇಲ್ಲಿ ನಮೂದಿಸಿ"),
    "send_button": ("Send", "ಕಳುಹಿಸಿ"),
    "clear_button": ("Clear", "ಅಳಿಸಿ"),
    "data_note": ("", "ಸೇವೆಗಳ ಮೂಲ ಮಾಹಿತಿ ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿರಬಹುದು."),
    "chat_note": ("", "ಚಾಟ್‌ಬಾಟ್ ಉತ್ತರಗಳು ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿರಬಹುದು."),
}


# Labels and messages used by the existing Gradio frontend.
_TRANSLATIONS.update({
    "app_title": ("DocuGuide", "DocuGuide"),
    "app_description": ("Intelligent Government Document and Application Assistance System", "ಬುದ್ಧಿವಂತ ಸರ್ಕಾರಿ ದಾಖಲೆ ಮತ್ತು ಅರ್ಜಿ ಸಹಾಯ ವ್ಯವಸ್ಥೆ"),
    "about": ("DocuGuide helps you understand selected **Karnataka government certificate services**: who can apply, which documents are listed, and the steps involved.\n\n**This is a student project, not a government website.** It does not accept applications, ask for login details or issue certificates.\n\n**How to read the labels**\n\n- ✅ **Verified** - checked against an official source on a recorded date\n- ⚠️ **Not yet verified** - recorded, but please confirm before relying on it\n- ❌ **Not available** - the dataset has no information", "ಕರ್ನಾಟಕ ಸರ್ಕಾರದ ಆಯ್ದ ಪ್ರಮಾಣಪತ್ರ ಸೇವೆಗಳ ಅರ್ಹತೆ, ಅಗತ್ಯ ದಾಖಲೆಗಳು ಮತ್ತು ಅರ್ಜಿ ಹಂತಗಳನ್ನು ತಿಳಿಯಲು DocuGuide ಸಹಾಯ ಮಾಡುತ್ತದೆ.\n\n**ಇದು ವಿದ್ಯಾರ್ಥಿಗಳ ಯೋಜನೆ, ಸರ್ಕಾರಿ ಜಾಲತಾಣವಲ್ಲ.** ಇಲ್ಲಿ ಅರ್ಜಿ ಸ್ವೀಕರಿಸುವುದಿಲ್ಲ, ಲಾಗಿನ್ ವಿವರಗಳನ್ನು ಕೇಳುವುದಿಲ್ಲ ಅಥವಾ ಪ್ರಮಾಣಪತ್ರಗಳನ್ನು ನೀಡುವುದಿಲ್ಲ.\n\n**ಗುರುತುಗಳ ಅರ್ಥ**\n\n- ✅ **ಪರಿಶೀಲಿಸಲಾಗಿದೆ** - ದಾಖಲಿಸಿದ ದಿನಾಂಕದಂದು ಅಧಿಕೃತ ಮೂಲವನ್ನು ಪರಿಶೀಲಿಸಲಾಗಿದೆ\n- ⚠️ **ಇನ್ನೂ ಪರಿಶೀಲಿಸಿಲ್ಲ** - ಬಳಸುವ ಮೊದಲು ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ\n- ❌ **ಲಭ್ಯವಿಲ್ಲ** - ದತ್ತಾಂಶದಲ್ಲಿ ಮಾಹಿತಿ ಇಲ್ಲ"),
    "covered": ("**Services currently covered:** {names}", "**ಪ್ರಸ್ತುತ ಒಳಗೊಂಡಿರುವ ಸೇವೆಗಳು:** {names}"),
    "find_service": ("Find a service", "ಸೇವೆಯನ್ನು ಹುಡುಕಿ"),
    "ask_docuguide": ("Ask DocuGuide", "DocuGuide ಅನ್ನು ಕೇಳಿ"),
    "search_label": ("Search by service name", "ಸೇವೆಯ ಹೆಸರಿನಿಂದ ಹುಡುಕಿ"),
    "search_placeholder": ("For example: income", "ಉದಾಹರಣೆಗೆ: income"),
    "select_service": ("Government service", "ಸರ್ಕಾರಿ ಸೇವೆ"),
    "choose_service": ("Choose a service from the list to see its details.", "ವಿವರಗಳನ್ನು ನೋಡಲು ಪಟ್ಟಿಯಿಂದ ಸೇವೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ."),
    "data_error": ("⚠️ **Service information could not be loaded.** Please check that `data/services.json` is a valid JSON list.", "⚠️ **ಸೇವೆಗಳ ಮಾಹಿತಿಯನ್ನು ಲೋಡ್ ಮಾಡಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ.** `data/services.json` ಸರಿಯಾದ JSON ಪಟ್ಟಿಯಾಗಿದೆಯೇ ಎಂದು ಪರಿಶೀಲಿಸಿ."),
    "no_services": ("⚠️ **No services found.** `data/services.json` is missing or empty.", "⚠️ **ಯಾವುದೇ ಸೇವೆಗಳು ಕಂಡುಬಂದಿಲ್ಲ.** `data/services.json` ಇಲ್ಲ ಅಥವಾ ಖಾಲಿಯಾಗಿದೆ."),
    "search_none": ("**No matching service is available.** DocuGuide currently covers: {available}.", "**ಹೊಂದಿಕೆಯಾಗುವ ಸೇವೆ ಲಭ್ಯವಿಲ್ಲ.** ಪ್ರಸ್ತುತ DocuGuide ಒಳಗೊಂಡಿರುವ ಸೇವೆಗಳು: {available}."),
    "search_all": ("Showing all services.", "ಎಲ್ಲಾ ಸೇವೆಗಳನ್ನು ತೋರಿಸಲಾಗುತ್ತಿದೆ."),
    "search_many": ("{count} services found. Choose one from the list.", "{count} ಸೇವೆಗಳು ಕಂಡುಬಂದಿವೆ. ಪಟ್ಟಿಯಿಂದ ಒಂದನ್ನು ಆಯ್ಕೆಮಾಡಿ."),
    "verified": ("**✅ Verified** on {date} - [official source]({url})", "**✅ ಪರಿಶೀಲಿಸಲಾಗಿದೆ**: {date} - [ಅಧಿಕೃತ ಮೂಲ]({url})"),
    "unverified": ("**⚠️ Not yet verified.** Please confirm these details with the official office or portal before applying.", "**⚠️ ಇನ್ನೂ ಪರಿಶೀಲಿಸಿಲ್ಲ.** ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ಮೊದಲು ಅಧಿಕೃತ ಕಚೇರಿ ಅಥವಾ ಪೋರ್ಟಲ್ ಮೂಲಕ ವಿವರಗಳನ್ನು ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ."),
    "not_available": ("Not available in the current dataset.", "ಪ್ರಸ್ತುತ ದತ್ತಾಂಶದಲ್ಲಿ ಲಭ್ಯವಿಲ್ಲ."),
    "checklist_note": ("Tick what you already have. Ticks are not saved or sent anywhere.", "ನಿಮ್ಮ ಬಳಿ ಇರುವ ದಾಖಲೆಗಳನ್ನು ಗುರುತು ಮಾಡಿ. ಗುರುತುಗಳನ್ನು ಉಳಿಸುವುದಿಲ್ಲ ಅಥವಾ ಎಲ್ಲಿಗೂ ಕಳುಹಿಸುವುದಿಲ್ಲ."),
    "documents_na": ("The record lists this as **NA** - no documents are named.", "ದಾಖಲೆಯಲ್ಲಿ **NA** ಎಂದು ನಮೂದಿಸಲಾಗಿದೆ - ಯಾವುದೇ ದಾಖಲೆಗಳ ಹೆಸರಿಲ್ಲ."),
    "application_procedure": ("How to apply", "ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ವಿಧಾನ"),
    "service_charge": ("Service charge", "ಸೇವಾ ಶುಲ್ಕ"),
    "awaiting_verification": ("Awaiting verification", "ಪರಿಶೀಲನೆ ಬಾಕಿಯಿದೆ"),
    "days": ("{value} days", "{value} ದಿನಗಳು"),
    "fees_heading": ("Fees and processing time", "ಶುಲ್ಕ ಮತ್ತು ಪ್ರಕ್ರಿಯೆಯ ಅವಧಿ"),
    "item": ("Item", "ವಿಷಯ"),
    "details": ("Details", "ವಿವರಗಳು"),
    "fees_note": ("These values appear once the record has been verified.", "ದಾಖಲೆಯನ್ನು ಪರಿಶೀಲಿಸಿದ ನಂತರ ಈ ವಿವರಗಳು ಕಾಣಿಸುತ್ತವೆ."),
    "open_official": ("Open the official government page ↗", "ಅಧಿಕೃತ ಸರ್ಕಾರಿ ಪುಟವನ್ನು ತೆರೆಯಿರಿ ↗"),
    "chat_intro": ("Ask about documents, eligibility, fees, processing time or steps. If you picked a service in the **Services** tab, you can ask follow-up questions without repeating its name.\n\nDo not type Aadhaar numbers, passwords, OTPs or other personal details.", "ದಾಖಲೆಗಳು, ಅರ್ಹತೆ, ಶುಲ್ಕ, ಪ್ರಕ್ರಿಯೆಯ ಅವಧಿ ಅಥವಾ ಹಂತಗಳ ಬಗ್ಗೆ ಕೇಳಿ. **ಸೇವೆಗಳು** ಟ್ಯಾಬ್‌ನಲ್ಲಿ ಸೇವೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿದ್ದರೆ, ಅದರ ಹೆಸರನ್ನು ಮತ್ತೆ ಹೇಳದೆ ಮುಂದಿನ ಪ್ರಶ್ನೆಗಳನ್ನು ಕೇಳಬಹುದು.\n\nಆಧಾರ್ ಸಂಖ್ಯೆ, ಪಾಸ್‌ವರ್ಡ್, OTP ಅಥವಾ ಇತರ ವೈಯಕ್ತಿಕ ವಿವರಗಳನ್ನು ನಮೂದಿಸಬೇಡಿ."),
    "chat_assistant": ("DocuGuide assistant", "DocuGuide ಸಹಾಯಕ"),
    "chat_suggestion": ("Ask a question, or pick a suggestion.", "ಪ್ರಶ್ನೆ ಕೇಳಿ ಅಥವಾ ಸಲಹೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ."),
    "chat_error": ("Sorry, I couldn't answer that because something went wrong while reading the service data.", "ಕ್ಷಮಿಸಿ, ಸೇವೆಯ ಮಾಹಿತಿಯನ್ನು ಓದುವಾಗ ಸಮಸ್ಯೆಯಾದ ಕಾರಣ ಉತ್ತರಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ."),
    "data_note": ("", "ಮೂಲ ಸೇವೆಯ ಹೆಸರುಗಳು, ದಾಖಲೆಗಳು ಮತ್ತು ವಿವರಗಳು ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿರಬಹುದು. ಸೇವೆಯ ಹೆಸರನ್ನು ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ಹುಡುಕಿ."),
    "chat_note": ("", "ಚಾಟ್‌ಬಾಟ್ ಪ್ರಶ್ನೆಗಳು ಮತ್ತು ಉತ್ತರಗಳು ಪ್ರಸ್ತುತ ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿರಬಹುದು."),
})

STRINGS = {
    code: {key: pair[index] for key, pair in _TRANSLATIONS.items()}
    for index, (_, code) in enumerate(LANG_CHOICES)
}


def lang_code(value):
    """Accept a code, display label or English language name; default to en."""
    if not isinstance(value, str):
        return DEFAULT_LANG
    normalized = value.strip().casefold()
    aliases = {"kannada": "kn"}
    for label, code in LANG_CHOICES:
        aliases[label.casefold()] = code
        aliases[code] = code
    return aliases.get(normalized, DEFAULT_LANG)


def t(key, lang=DEFAULT_LANG, **kwargs):
    """Look up a UI string, fall back to English or the key, and format fields."""
    text = STRINGS[lang_code(lang)].get(key, STRINGS[DEFAULT_LANG].get(key, key))
    return text.format(**kwargs) if kwargs else text
