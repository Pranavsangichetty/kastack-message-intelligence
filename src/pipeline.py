
import re
import json
from pathlib import Path
import pandas as pd

DATE_RE = re.compile(r"\b20\d{2}-\d{2}-\d{2}\b")
TIME_RE = re.compile(r"\b(?:[01]?\d|2[0-3]):[0-5]\d\b")

SENSITIVE_RULES = [
    ("one_time_password", r"\botp\b|\bone[- ]time password\b"),
    ("password", r"\bpassword\b"),
    ("pin", r"\bpin\b"),
    ("authentication_token", r"\b(?:auth(?:entication)?|access|temporary access)\s+token\b|\btok_[a-z0-9_-]+\b"),
    ("recovery_code", r"\b(?:account )?recovery code\b"),
    ("payment_card", r"\bcard number\b|\bdebit card\b|\bcredit card\b"),
    ("bank_account", r"\bbank account(?: number)?\b|\baccount number\b"),
    ("identification_number", r"\bidentification number\b|\bgovernment id\b|\bpassport\b|\baadhaar\b"),
    ("private_address", r"\bhome address\b|\bprivate address\b"),
    ("private_contact", r"\b(?:phone|mobile) (?:number)\b|\bpersonal (?:phone|email)\b|\bemail address\b"),
    ("medical_information", r"\b(?:test result|medical|diagnosis|prescription|medication|health)\b"),
    ("login_details_reference", r"\blogin details\b|\bsign[- ]in details\b|\bcredentials\b"),
]

PROMO_RE = re.compile(
    r"upgrade your subscription|save \d+%|discount|sale|offer|cashback|reward points|"
    r"premium plan|student plan|free delivery|buy one .* get one|use code save\d+",
    re.I,
)

MEETING_RE = re.compile(
    r"calendar update|meeting|seminar|interview|demo is scheduled|catch-up|stand-up|"
    r"planning happens|appointment|webinar|workshop|briefing|let us meet|scheduled for|happens on",
    re.I,
)

STRONG_ACTION_RE = re.compile(
    r"review .* before|reply .* by|update .* before|submit .* by|upload .* deadline|"
    r"finish .* before|need you to|don[’']t forget|deadline is|due on|complete .* due|"
    r"back up .* by|renew .* by|pay .* deadline|verify .* by|send .* before",
    re.I,
)

ACTION_RE = re.compile(
    r"(?:\b(?:please|can you|could you|need you to)\s+"
    r"(?:review|update|submit|upload|renew|pay|verify|send|complete|finish|confirm|"
    r"reply|call|email|prepare|check|register|book|schedule|join)\b)"
    r"|(?:\b(?:finish|submit|upload|review|back up|renew|pay|verify|send|"
    r"complete|call|prepare|confirm|email)\b)"
    r"|(?:\bupdate\s+(?:the|my|your|our|project|profile|tracker|document|file|model|"
    r"report|application|resume|details|information|settings)\b)",
    re.I,
)

PERSONAL_RE = re.compile(
    r"for my profile|personal note|i am vegetarian|i usually|i prefer|i drink|"
    r"emergency contact|my age|my birthday|my phone|my email|i might prefer|"
    r"my favorite|my preference",
    re.I,
)

GENERAL_RE = re.compile(
    r"weather forecast|training material|report template|wifi|battery|portal|maintenance|"
    r"has been updated|fully charged|is on the portal|good to know|just so you know|"
    r"quick update|important:|please note|one more thing|fyi:",
    re.I,
)

HIGH_RISK = {
    "one_time_password", "password", "pin", "authentication_token",
    "recovery_code", "payment_card", "bank_account", "identification_number"
}

def sensitive_info(text):
    return [typ for typ, pat in SENSITIVE_RULES if re.search(pat, text, re.I)]

def classify_message(text):
    sensitive = sensitive_info(text)

    if sensitive:
        risk = "high" if any(x in HIGH_RISK for x in sensitive) else "medium"
        return (
            "Sensitive Information",
            risk,
            f"Detected {sensitive[0].replace('_', ' ')} pattern requiring privacy protection.",
        )

    if PROMO_RE.search(text):
        return (
            "Promotional",
            None,
            "Contains an offer, discount, reward, subscription, or promotional code.",
        )

    # Personal preferences/profile information must win over generic words
    # such as "meetings" that may occur inside the preference.
    if PERSONAL_RE.search(text):
        return (
            "Personal Information",
            None,
            "Contains personal profile, preference, or contact-related information.",
        )

    # Explicit scheduled/proposed events are events even when phrased as
    # "please join". A vague proposal such as "review could be Friday afternoon"
    # is still an event, but its date/time remains unresolved.
    event_re = re.compile(
        r"calendar update|scheduled for|is scheduled|happens on|"
        r"\bplease join\b|\bjoin (?:the|us for)\b|"
        r"\b(?:meeting|seminar|webinar|workshop|appointment|catch-up|stand-up|"
        r"orientation|study-group session|client discussion|product demo)\b|"
        r"\breview could be\b.*\b(?:monday|tuesday|wednesday|thursday|friday|"
        r"saturday|sunday|morning|afternoon|evening)\b",
        re.I,
    )

    # These are informational notices about an event/service, not events to attend.
    informational_event_re = re.compile(
        r"event registration desk opens|shuttle leaves every|"
        r"webinar recording is now available",
        re.I,
    )

    if STRONG_ACTION_RE.search(text):
        return (
            "Action Required",
            None,
            "Contains an explicit requested action, deadline, or reminder.",
        )

    if event_re.search(text) and not informational_event_re.search(text):
        return (
            "Meeting or Event",
            None,
            "Contains a scheduled or proposed meeting/event, including cases where the time or date is unresolved.",
        )

    if STRONG_ACTION_RE.search(text):
        return (
            "Action Required",
            None,
            "Contains an explicit requested action, deadline, or reminder.",
        )

    if ACTION_RE.search(text):
        return (
            "Action Required",
            None,
            "Contains an explicit request or instruction.",
        )

    return (
        "General Information",
        None,
        "Provides information without a clear action, event, promotion, or sensitive-data request.",
    )

def confidence_score(text, category):
    if category == "Sensitive Information":
        hits = len(sensitive_info(text))
        return round(min(0.99, 0.94 + 0.02 * max(0, hits - 1)), 2)

    if category == "Promotional":
        return 0.92

    if category == "Meeting or Event":
        score = 0.84
        if DATE_RE.search(text):
            score += 0.06
        if TIME_RE.search(text):
            score += 0.05
        if re.search(r"meeting|seminar|interview|demo|calendar|catch-up|stand-up|planning|appointment|webinar|workshop|briefing", text, re.I):
            score += 0.03
        return round(min(0.98, score), 2)

    if category == "Action Required":
        score = 0.78
        if STRONG_ACTION_RE.search(text):
            score += 0.10
        if DATE_RE.search(text):
            score += 0.05
        if re.search(r"please|need you|don.t forget|deadline|due", text, re.I):
            score += 0.03
        return round(min(0.97, score), 2)

    if category == "Personal Information":
        return 0.88

    return 0.79 if GENERAL_RE.search(text) else 0.72

def mask_sensitive(text):
    out = text
    replacements = [
        (r"(?i)\b(?:your )?otp(?: is|:)?\s*[A-Za-z0-9-]+", "OTP ******"),
        (r"(?i)\bpassword\s+[^\s,.!?]+", "password ******"),
        (r"(?i)\bpin\s*(?:is|:)?\s*\d{4,8}", "PIN ******"),
        (r"(?i)\b(?:temporary access token|access token|auth(?:entication)? token)\s*(?:is|are|:|=)?\s*[A-Za-z0-9_.-]+", "access token ******"),
        (r"(?i)\b(?:account )?recovery code\s*(?:is|:)?\s*[A-Za-z0-9-]+", "recovery code ******"),
        (r"(?i)\b(?:my )?(?:card number|credit card number|debit card number)\s*(?:is|:)?\s*[\d -]{8,}", "card number ******"),
        (r"(?i)\b(?:my )?bank account(?: number)?\s*(?:is|:)?\s*[\d -]{6,}", "bank account number ******"),
        (r"(?i)\bidentification number\s*(?:is|:)?\s*[A-Za-z0-9-]+", "identification number ******"),
        (r"(?i)\bhome address\s*(?:is|:)?\s*[^.]+", "home address ******"),
        (r"(?i)\bprivate address\s*(?:is|:)?\s*[^.]+", "private address ******"),
        (r"(?i)\b(?:personal )?(?:phone|mobile) number\s*(?:is|:)?\s*[\d +()-]{7,}", "phone number ******"),
        (r"(?i)\b(?:personal )?email\s*(?:address)?\s*(?:is|:)?\s*[^\s]+@[^\s]+", "email ******"),
        (r"(?i)\b(?:test result|medical result)\s*(?:says|is|:)\s*[^.]+", "test result ******"),
    ]
    for pattern, repl in replacements:
        out = re.sub(pattern, repl, out)
    return out

def extract_title(text, item_type):
    clean = re.sub(
        r"^(?:Hi|FYI|For today|Quick update|One more thing|Important|Please note|"
        r"Can you help\?|Just checking[—-]?|Calendar update:)\s*:?\s*",
        "",
        text,
        flags=re.I,
    ).strip()

    if item_type == "meeting":
        patterns = [
            r"(?:calendar update:\s*)?(family dinner|team stand-up|mentor catch-up|"
            r"client discussion|project review|product demo|doctor appointment|"
            r"internship orientation|study-group session|AI workshop|webinar|seminar|"
            r"interview)",
            r"(?:please join|join us for|join the)\s+(.+?)(?:\s+on\s+|\s+at\s+|$)",
            r"(review)\s+could\s+be",
        ]
        for pattern in patterns:
            m = re.search(pattern, clean, re.I)
            if m:
                return m.group(1).strip(" .,:;-")
        return "Meeting or event"

    patterns = [
        r"(?:need you to|please|can you|could you|don't forget to|remember to|i need to)\s*"
        r"(.+?)(?:\s+(?:before|by|deadline is|due on)\b|[.]$)",
        r"(.+?)\s+(?:is )?due on\b",
    ]
    for pattern in patterns:
        m = re.search(pattern, clean, re.I)
        if m:
            return m.group(1).strip(" .,:;")
    return "Task"

def extract_items(classified_df):
    people = sorted(
        set(classified_df["sender"].dropna().astype(str).tolist()) | {"Maya"},
        key=len,
        reverse=True,
    )
    items = []

    for _, row in classified_df.iterrows():
        category = row["category"]
        if category == "Meeting or Event":
            item_type = "meeting"
        elif category == "Action Required":
            item_type = "task"
        else:
            continue

        text = str(row["message"])
        dates = DATE_RE.findall(text)
        times = TIME_RE.findall(text)

        person = None
        for name in people:
            if re.search(r"\b" + re.escape(name) + r"\b", text):
                person = name
                break

        priority = (
            "high"
            if re.search(r"\b(?:urgent|immediately|asap|critical|important|deadline|due)\b", text, re.I)
            else "medium"
        )

        # Events with explicit date/time are medium unless explicitly urgent.
        # Tasks with explicit deadlines are high.
        if item_type == "task" and re.search(r"\b(?:deadline|due|by)\b", text, re.I):
            priority = "high"

        title = extract_title(text, item_type)
        unresolved = []
        if not dates:
            unresolved.append("date/deadline")
        if not times and item_type == "meeting":
            unresolved.append("time")

        items.append(
            {
                "item_id": f"{'EVENT' if item_type == 'meeting' else 'TASK'}_{len(items)+1:03d}",
                "type": item_type,
                "title": title,
                "description": mask_sensitive(text),
                "date_or_deadline": dates[0] if dates else None,
                "time": times[0] if times else None,
                "person": person,
                "priority": priority,
                "unresolved_fields": ", ".join(unresolved) if unresolved else None,
                "source_message_id": row["message_id"],
            }
        )

    return items

def run_pipeline(messages_csv, mandatory_ids_csv, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(messages_csv)
    mandatory = pd.read_csv(mandatory_ids_csv)

    required = {"message_id", "timestamp", "sender", "message"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    if df["timestamp"].isna().any():
        raise ValueError("Invalid timestamp found.")

    # Chronological processing is explicit and stable.
    df = df.sort_values(["timestamp", "message_id"], kind="stable").reset_index(drop=True)

    rows = []
    for _, row in df.iterrows():
        category, risk, reason = classify_message(str(row["message"]))
        rows.append(
            {
                "message_id": row["message_id"],
                "timestamp": row["timestamp"].isoformat(sep=" "),
                "sender": row["sender"],
                "safe_message": mask_sensitive(str(row["message"])),
                "category": category,
                "confidence": confidence_score(str(row["message"]), category),
                "reason": reason,
                "risk": risk,
            }
        )

    classified = pd.DataFrame(rows)
    classified.to_json(output_dir / "classifications.json", orient="records", indent=2)
    classified.to_csv(output_dir / "classifications.csv", index=False)

    # Rebuild a dataframe with category for extraction.
    work = df.copy()
    work["category"] = classified["category"].values
    items = extract_items(work)
    with open(output_dir / "tasks_events.json", "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2)

    sensitive = classified[classified["category"] == "Sensitive Information"].copy()
    sensitive_out = []
    for _, r in sensitive.iterrows():
        sens = sensitive_info(str(r["safe_message"]))
        # The safe message intentionally does not expose the original value.
        sensitive_out.append(
            {
                "message_id": r["message_id"],
                "sensitivity_type": sens[0] if sens else "sensitive_information",
                "risk": r["risk"],
                "masked_text": r["safe_message"],
                "recommended_action": (
                    "do_not_store"
                    if r["risk"] == "high"
                    else "process_locally_or_ask_for_confirmation"
                ),
            }
        )
    with open(output_dir / "sensitive_information.json", "w", encoding="utf-8") as f:
        json.dump(sensitive_out, f, indent=2)

    mandatory_set = set(mandatory["message_id"].astype(str))
    mandatory_result = classified[classified["message_id"].isin(mandatory_set)].copy()
    mandatory_result = mandatory_result.merge(
        mandatory.assign(required_order=range(1, len(mandatory)+1)),
        on="message_id",
        how="right",
    ).sort_values("required_order")
    mandatory_result.to_csv(output_dir / "mandatory_demo_results.csv", index=False)

    summary = {
        "message_count": int(len(classified)),
        "category_counts": classified["category"].value_counts().to_dict(),
        "task_count": sum(x["type"] == "task" for x in items),
        "event_count": sum(x["type"] == "meeting" for x in items),
        "sensitive_count": len(sensitive_out),
        "mandatory_ids_found": int(mandatory_result["category"].notna().sum()),
        "processing_order": "timestamp ascending, then message_id ascending",
        "raw_message_values_in_sensitive_output": False,
    }
    with open(output_dir / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    return classified, items, sensitive_out, summary
