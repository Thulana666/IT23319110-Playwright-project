"""
input_classifier.py - Singlish Input Type Classifier
======================================================
Analyzes each Singlish input and identifies which input types it covers,
along with the evidence or rationale for each classification.

Input types detected (based on ITPM Assignment Appendix 2):
  1. Question forms
  2. Requests
  3. Inputs with punctuation marks
  4. Romanization / Spelling Variants
  5. Isolated English Word Insertions in Singlish
  6. Multi-Word English Phrases in Singlish
  7. English Digital Terms in Singlish
  8. Platform/App Names in Singlish
  9. Inputs with Time Formats
 10. Inputs with Slang and Casual Phrasing
 11. Inputs with Numbers / Numeric Expressions
 12. Statements / Declarative sentences
 13. Exclamatory inputs
 14. Greetings and Farewells
 15. Inputs with Emoticons or Symbols
"""

import re


# ─────────────────────────────────────────────
# Known word lists for classification
# ─────────────────────────────────────────────

# Common English words that appear in Singlish text
ENGLISH_WORDS = {
    "meeting", "office", "check", "thanks", "thank", "please", "send",
    "call", "message", "phone", "file", "mail", "email", "link", "click",
    "download", "upload", "update", "install", "open", "close", "start",
    "stop", "save", "delete", "share", "copy", "paste", "print", "scan",
    "charge", "connect", "disconnect", "restart", "login", "logout",
    "password", "username", "account", "data", "network", "wifi", "signal",
    "battery", "screen", "camera", "photo", "video", "audio", "music",
    "game", "app", "software", "hardware", "system", "server", "online",
    "offline", "busy", "free", "ok", "sorry", "help", "wait", "confirm",
    "cancel", "submit", "register", "verify", "approve", "reject",
    "report", "assignment", "project", "deadline", "exam", "lecture",
    "class", "lab", "library", "campus", "bus", "ticket", "receipt",
    "invoice", "payment", "order", "delivery", "package", "parcel",
    "driver", "location", "address", "map", "route", "time", "date",
    "morning", "evening", "night", "today", "tomorrow", "yesterday",
    "week", "month", "year", "monday", "tuesday", "wednesday",
    "thursday", "friday", "saturday", "sunday", "before", "after",
    "bluetooth", "hotspot", "reboot", "format", "backup", "folder",
    "document", "spreadsheet", "presentation", "table", "chart",
    "dashboard", "notification", "alert", "reminder", "schedule",
    "calendar", "event", "note", "list", "task", "bug", "error",
    "fix", "issue", "problem", "solution", "result", "test", "pass",
    "fail", "complete", "pending", "progress", "done", "finish",
    "group", "team", "member", "admin", "user", "manager", "chat",
    "forward", "reply", "inbox", "outbox", "draft", "spam",
    "block", "mute", "unmute", "record", "play", "pause",
}

# Platform / App names
PLATFORM_NAMES = {
    "zoom", "whatsapp", "facebook", "instagram", "twitter", "tiktok",
    "youtube", "google", "gmail", "outlook", "teams", "skype", "telegram",
    "viber", "snapchat", "linkedin", "pinterest", "reddit", "discord",
    "slack", "dropbox", "drive", "onedrive", "icloud", "safari",
    "chrome", "firefox", "edge", "opera", "windows", "android", "ios",
    "iphone", "samsung", "huawei", "xiaomi", "oppo", "vivo", "realme",
    "paypal", "stripe", "uber", "grab", "pickme", "netflix", "spotify",
    "amazon", "ebay", "alibaba", "daraz", "excel", "word", "powerpoint",
}

# Digital / Tech terms
DIGITAL_TERMS = {
    "link", "email", "mail", "wifi", "bluetooth", "hotspot", "password",
    "username", "url", "website", "webpage", "browser", "server",
    "database", "cloud", "api", "vpn", "ip", "dns", "http", "https",
    "html", "css", "java", "python", "code", "script", "debug",
    "compile", "deploy", "repository", "commit", "push", "pull",
    "merge", "branch", "tag", "release", "version", "update",
    "download", "upload", "install", "uninstall", "setup", "config",
    "log", "crash", "reboot", "restart", "shutdown", "startup",
    "screenshot", "wallpaper", "ringtone", "notification", "popup",
    "cookie", "cache", "storage", "memory", "ram", "rom", "cpu", "gpu",
    "ssd", "hdd", "usb", "hdmi", "sim", "qr",
}

# Slang / Casual phrasing words in Singlish
SLANG_WORDS = {
    "machann", "machan", "machang", "macho", "bro", "bruh",
    "eyaal", "eyal", "eyala", "yakko", "yakka",
    "kolla", "kollo", "kollan", "gon", "gonaa",
    "nangi", "akki", "aiyya", "malli",
    "da", "ne", "na", "ko", "ban", "pa", "men", "ado", "aney",
    "mokada", "mokakda", "kohomada", "kawada", "kawda",
    "habai", "hari", "podi", "loku", "hondai", "nah",
    "yo", "yako", "pakaya", "eke", "inne",
    "set", "kollo", "ado", "apo", "api", "umba",
    "huththo", "bung", "pako",
}

# Greeting / Farewell words
GREETING_WORDS = {
    "ayubowan", "ayubovan", "hello", "hi", "hey",
    "subha", "suba", "udeesan", "udesanak",
    "good morning", "good evening", "good night",
    "bye", "buhuti", "gihin ennam", "gihin",
    "welcome", "jayawewa", "sthuthi", "thanks", "thank",
    "namaste",
}

# Romanization variants — common Singlish spelling variations
ROMANIZATION_PATTERNS = [
    (r"\beke\b.*\bekee\b|\bekee\b.*\beke\b", "'eke' and 'ekee'"),
    (r"\beka\b.*\bekak\b|\bekak\b.*\beka\b", "'eka' and 'ekak'"),
    (r"\bunta\b|\buntaa\b", "'unta'/'untaa'"),
    (r"\bmata\b|\bmataa\b", "'mata'/'mataa'"),
    (r"\boyata\b|\boyataa\b", "'oyata'/'oyataa'"),
    (r"\bkaran\b|\bkarann\b|\bkaranna\b", "'karan'/'karann'/'karanna'"),
    (r"\bhari\b|\bharri\b|\bhariy\b", "'hari'/'harri'"),
    (r"(?:ee|ii|oo|uu|aa|nn|ll|kk|pp|tt|dd|mm|ss)", "doubled vowels/consonants"),
    (r"\bth\b|\bkh\b|\bph\b|\bsh\b|\bch\b", "aspirated consonants"),
]


def classify_input(singlish_text: str) -> list[dict]:
    """
    Analyze a Singlish input string and identify which input types it covers.

    Parameters
    ----------
    singlish_text : str
        The Singlish input text to classify.

    Returns
    -------
    list[dict]
        List of dicts with keys:
        - 'type'     : Name of the input type
        - 'evidence' : Evidence or rationale string
    """
    text = singlish_text.strip()
    text_lower = text.lower()
    words = re.findall(r"[a-zA-Z']+", text_lower)
    classifications = []

    # ── 1. Question forms ──
    if "?" in text or any(w in words for w in ["mokada", "mokakda", "kohomada", "kawada", "kawda", "aeda", "aeyi"]):
        classifications.append({
            "type": "Question forms",
            "evidence": "Rationale: The overall message is a question"
            + (", contains '?'" if "?" in text else "")
        })

    # ── 2. Requests ──
    request_indicators = [w for w in words if w in {"please", "karunakara", "karunakarala", "puluwanda", "kiyanna", "yawanna", "denna", "karanna", "ewanna", "send", "give"}]
    if request_indicators:
        # Find a phrase around the request word for evidence
        evidence_words = ", ".join(f"'{w}'" for w in set(request_indicators))
        classifications.append({
            "type": "Requests",
            "evidence": f"Evidence: Input contains request indicators: {evidence_words}"
        })

    # ── 3. Inputs with punctuation marks ──
    punctuation_found = [ch for ch in text if ch in "?.,!;:'\"()-"]
    if punctuation_found:
        unique_punct = ", ".join(sorted(set(punctuation_found)))
        classifications.append({
            "type": "Inputs with punctuation marks",
            "evidence": f"Rationale: It uses punctuation such as {unique_punct}"
        })

    # ── 4. Romanization / Spelling Variants ──
    roman_evidence = []
    for pattern, desc in ROMANIZATION_PATTERNS:
        if re.search(pattern, text_lower):
            roman_evidence.append(desc)
    if roman_evidence:
        classifications.append({
            "type": "Romanization / Spelling Variants",
            "evidence": f"Rationale: Contains romanization variants — {'; '.join(roman_evidence)}"
        })

    # ── 5. Isolated English Word Insertions in Singlish ──
    isolated_english = [w for w in words if w in ENGLISH_WORDS and w not in PLATFORM_NAMES]
    if isolated_english:
        sample = ", ".join(f"'{w}'" for w in list(dict.fromkeys(isolated_english))[:6])
        classifications.append({
            "type": "Isolated English Word Insertions in Singlish",
            "evidence": f"Rationale: Single words such as {sample} are inserted in between Singlish text"
        })

    # ── 6. Multi-Word English Phrases in Singlish ──
    # Detect 2+ consecutive English words
    english_phrases = []
    consecutive = []
    for w in re.findall(r"[a-zA-Z']+", text):
        if w.lower() in ENGLISH_WORDS or w.lower() in PLATFORM_NAMES or w.lower() in DIGITAL_TERMS:
            consecutive.append(w)
        else:
            if len(consecutive) >= 2:
                english_phrases.append(" ".join(consecutive))
            consecutive = []
    if len(consecutive) >= 2:
        english_phrases.append(" ".join(consecutive))

    if english_phrases:
        sample = "; ".join(f'"{p}"' for p in english_phrases[:3])
        classifications.append({
            "type": "Multi-Word English Phrases in Singlish",
            "evidence": f"Rationale: Two or more consecutive English words such as {sample} inserted inside the Singlish input"
        })

    # ── 7. English Digital Terms in Singlish ──
    digital_found = [w for w in words if w in DIGITAL_TERMS]
    if digital_found:
        sample = ", ".join(f"'{w}'" for w in list(dict.fromkeys(digital_found))[:5])
        classifications.append({
            "type": "English Digital Terms in Singlish",
            "evidence": f"Rationale: Input includes words such as {sample}"
        })

    # ── 8. Platform/App Names in Singlish ──
    platforms_found = [w for w in words if w in PLATFORM_NAMES]
    if platforms_found:
        sample = ", ".join(f"'{w.capitalize()}'" for w in list(dict.fromkeys(platforms_found))[:5])
        classifications.append({
            "type": "Platform/App Names in Singlish",
            "evidence": f"Rationale: Input includes words such as {sample}"
        })

    # ── 9. Inputs with Time Formats ──
    time_matches = re.findall(r"\b\d{1,2}(?::\d{2})?\s*(?:am|pm|a\.m|p\.m)\b", text_lower)
    if not time_matches:
        time_matches = re.findall(r"\b(?:morning|evening|night|udee?|hawaasa|raathri)\b", text_lower)
    if time_matches:
        sample = ", ".join(f"'{t}'" for t in time_matches[:3])
        classifications.append({
            "type": "Inputs with Time Formats",
            "evidence": f"Rationale: Input includes {sample}"
        })

    # ── 10. Inputs with Slang and Casual Phrasing ──
    slang_found = [w for w in words if w in SLANG_WORDS]
    if slang_found:
        sample = ", ".join(f"'{w}'" for w in list(dict.fromkeys(slang_found))[:5])
        classifications.append({
            "type": "Inputs with Slang and Casual Phrasing",
            "evidence": f"Rationale: Input includes {sample}"
        })

    # ── 11. Inputs with Numbers / Numeric Expressions ──
    numbers_found = re.findall(r"\b\d+\b", text)
    if numbers_found:
        sample = ", ".join(f"'{n}'" for n in numbers_found[:5])
        classifications.append({
            "type": "Inputs with Numbers / Numeric Expressions",
            "evidence": f"Rationale: Input contains numeric values such as {sample}"
        })

    # ── 12. Exclamatory inputs ──
    if "!" in text:
        classifications.append({
            "type": "Exclamatory inputs",
            "evidence": "Rationale: Input contains exclamation mark(s) '!'"
        })

    # ── 13. Greetings and Farewells ──
    greetings_found = [w for w in words if w in GREETING_WORDS]
    # Also check multi-word greetings
    for greeting in ["good morning", "good evening", "good night", "gihin ennam"]:
        if greeting in text_lower:
            greetings_found.append(greeting)
    if greetings_found:
        sample = ", ".join(f"'{g}'" for g in list(dict.fromkeys(greetings_found))[:4])
        classifications.append({
            "type": "Greetings and Farewells",
            "evidence": f"Rationale: Input includes {sample}"
        })

    # ── 14. Statements / Declarative sentences ──
    # If none of the above special types matched strongly, it's a basic statement
    if not any(c["type"] in ["Question forms", "Requests", "Exclamatory inputs"] for c in classifications):
        classifications.append({
            "type": "Statements / Declarative sentences",
            "evidence": "Rationale: The input is a declarative statement"
        })

    # ── 15. Inputs with Emoticons or Symbols ──
    emoticons = re.findall(r"[:;]-?[)(DPp/\\|]|<3|[😀-🙏🤣🤔👍👎🔥💯❤️]", text)
    special_symbols = re.findall(r"[#@&$%^*~`{}|<>]", text)
    if emoticons or special_symbols:
        found = emoticons + special_symbols
        sample = ", ".join(f"'{s}'" for s in found[:5])
        classifications.append({
            "type": "Inputs with Emoticons or Symbols",
            "evidence": f"Rationale: Input contains symbols such as {sample}"
        })

    return classifications


def format_classifications(classifications: list[dict]) -> tuple[str, str]:
    """
    Format the classifications into two strings for Excel columns G and H.

    Parameters
    ----------
    classifications : list[dict]
        Output from classify_input().

    Returns
    -------
    tuple[str, str]
        (input_types_str, evidence_str) — newline-separated values for columns G and H.
    """
    if not classifications:
        return ("Unclassified", "No matching input type detected")

    types_list = []
    evidence_list = []

    for c in classifications:
        types_list.append(c["type"])
        evidence_list.append(f"{c['type']}: {c['evidence']}")

    input_types_str = "\n".join(types_list)
    evidence_str = "\n".join(evidence_list)

    return input_types_str, evidence_str
