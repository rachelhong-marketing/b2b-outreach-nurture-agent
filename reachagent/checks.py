"""Pre-send checks on every drafted touch. Findings are warnings for a person to fix, not a legal opinion."""
import re

PLACEHOLDER = re.compile(r"\[add: [^\]]+\]")
NUMBER = re.compile(r"\$?\d[\d,.]*(%|x|k|m)?(?![a-z])", re.I)


def claim_numbers(messaging):
    nums = set()
    for p in messaging.get("proof", []):
        nums |= {m.group(0).strip(".,").lower() for m in NUMBER.finditer(p["claim"])}
    return nums


def check_touch(t, rules, messaging, contact_country=""):
    c = rules["checks"]; out = []
    text = (t["subject"] + " " + t["body"])
    if t["status"] == "skipped":
        return out
    if PLACEHOLDER.search(text):
        out.append(("fail", "Unfilled placeholder: " + ", ".join(sorted(set(PLACEHOLDER.findall(text))))))
    low = text.lower()
    for w in c["banned_phrases"]:
        if w in low:
            out.append(("fail", f"Risky or spammy phrase: '{w}'"))
    approved = claim_numbers(messaging)
    for m in NUMBER.finditer(t["body"] + " " + t["subject"]):
        tok = m.group(0).strip(".,").lower()
        if tok in approved or not (m.group(1) or "$" in tok):
            continue
        out.append(("fail", f"Number '{tok}' is not in the approved claims"))
    if t["channel"] == "email":
        if len(t["subject"]) > c["email_subject_max_chars"]:
            out.append(("warn", f"Subject is {len(t['subject'])} characters (limit {c['email_subject_max_chars']})"))
        words = len(t["body"].split())
        if words > c["email_body_max_words"]:
            out.append(("warn", f"Body is {words} words (limit {c['email_body_max_words']})"))
        if t["touch"].startswith("nurture_"):
            if "unsubscribe" not in t["body"].lower():
                out.append(("fail", "No unsubscribe link"))
            if rules["mail_footer"] not in t["body"]:
                out.append(("fail", "No postal address footer"))
        elif rules["unsubscribe_line"] not in t["body"]:
            out.append(("fail", "No opt-out line"))
        if contact_country in rules["review_countries"]:
            out.append(("warn", f"{contact_country}: confirm consent and lawful basis before sending"))
    if t["touch"].startswith("signal_"):
        for w in c["signal_banned_phrases"]:
            if w in low:
                out.append(("fail", f"Sounds like you watched them: '{w}'. Thank them or offer something useful instead"))
        if len(t["body"]) > c["signal_note_max_chars"]:
            out.append(("fail", f"Note is {len(t['body'])} characters (limit {c['signal_note_max_chars']}). Keep it short"))
    if t["touch"] == "linkedin_connect" and len(t["body"]) > c["linkedin_note_max_chars"]:
        out.append(("fail", f"Connection note is {len(t['body'])} characters (limit {c['linkedin_note_max_chars']}). {c['limits_note']}"))
    if t["touch"] == "linkedin_message" and len(t["body"]) > c["linkedin_message_max_chars"]:
        out.append(("fail", f"Message is {len(t['body'])} characters (limit {c['linkedin_message_max_chars']})"))
    if t["channel"] == "mail" and not t["tracking_url"]:
        out.append(("fail", "Direct mail piece has no tracking link"))
    return out
