"""Lane B: clean the contact export, map the buying committee by title, and find the gaps."""
import re
from . import data as D

ROLE_ORDER = ["economic_buyer", "technical_evaluator", "champion"]


def _has(words, text):
    return any(re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", text) for w in words)


def classify(title, rules):
    """Return (role, ambiguous, matched_roles). Title matching is a first guess for a person to review."""
    t = (title or "").lower()
    matched = []
    for role in ROLE_ORDER:
        spec = rules["roles"][role]
        if not _has(spec["title_words"], t):
            continue
        if role == "champion" and not _has(spec.get("function_words", []), t):
            continue
        matched.append(role)
    if not matched:
        return "end_user", False, []
    return matched[0], len(matched) > 1, matched


def channels(c, rules):
    """Which channels this contact can be reached on, with the reason for any that are blocked."""
    ok, blocked = [], {}
    prefix = D.norm_email(c["email"]).split("@")[0]
    if not c["email"].strip():
        blocked["email"] = "no email"
    elif prefix in rules["contacts"]["generic_prefixes"]:
        blocked["email"] = "generic address"
    elif c["email_status"].strip() not in rules["contacts"]["valid_email_status"]:
        blocked["email"] = f"email status is {c['email_status'].strip() or 'blank'}"
    else:
        ok.append("email")
    for ch, field, label in (("linkedin", "linkedin_url", "no LinkedIn URL"), ("phone", "phone", "no phone number")):
        if c.get(field, "").strip():
            ok.append(ch)
        else:
            blocked[ch] = label
    addr = [c.get(k, "").strip() for k in ("mail_street", "mail_city", "mail_state", "mail_zip")]
    if all(addr):
        if c.get("country", "United States").strip() in ("United States", ""):
            ok.append("mail")
        else:
            blocked["mail"] = "direct mail is set up for US addresses only"
    else:
        blocked["mail"] = "incomplete mailing address"
    return ok, blocked


def analyze(account, contacts, rules, ctx, as_of):
    """Return the contact records with flags, the committee, the gaps and the contacts to use."""
    cfg = rules["contacts"]
    seen, recs = {}, []
    for c in sorted(contacts, key=lambda c: c["contact_id"]):
        email = D.norm_email(c["email"])
        role, ambiguous, matched = classify(c["title"], rules)
        ok, blocked = channels(c, rules)
        issues = []
        key = email or (c["first_name"] + c["last_name"]).lower()
        if key in seen:
            issues.append(f"duplicate of {seen[key]}")
        else:
            seen[key] = c["contact_id"]
        if email in ctx["sup_email"]:
            issues.append("do-not-contact: " + ctx["sup_email"][email])
        crm = ctx["crm"].get(email)
        if crm and crm.get("status") in rules["owned_crm_statuses"]:
            issues.append(f"already {crm['status']} in the CRM with {crm.get('owner', 'an owner')}")
        d = D.parse_date(c.get("last_verified", ""))
        if d is None:
            issues.append("no verification date")
        elif (as_of - d).days > cfg["freshness_days"]:
            issues.append(f"data last verified {d} ({(as_of - d).days} days ago): re-verify before use")
        if c["email_status"].strip() == "invalid":
            issues.append("email marked invalid")
        if ambiguous:
            issues.append("title matches more than one role (" + ", ".join(matched) + "): confirm the role")
        usable = not any(i.startswith(("duplicate", "do-not-contact", "already", "data last", "no verification")) for i in issues) and bool(ok)
        recs.append({**c, "role": role, "channels": ok, "blocked": blocked, "issues": issues, "usable": usable})
    needed = cfg["committee_by_tier"][account["tier"]]
    have = {}
    for r in recs:
        if r["usable"] and r["role"] in needed and r["role"] not in have:
            have[r["role"]] = r
    gaps = []
    for role in needed:
        if role not in have:
            existing = [r for r in recs if r["role"] == role]
            why = "a contact exists but is not usable (" + "; ".join(existing[0]["issues"] or ["no reachable channel"]) + ")" if existing else "no contact"
            gaps.append({"type": "role", "account_id": account["account_id"], "contact_id": "", "role": role, "detail": f"No usable {rules['roles'][role]['label']}: {why}"})
    for r in recs:
        for i in r["issues"]:
            gaps.append({"type": "quality", "account_id": account["account_id"], "contact_id": r["contact_id"], "role": r["role"], "detail": f"{r['first_name']} {r['last_name']}: {i}"})
    want = cfg["needed_channels_by_tier"][account["tier"]]
    for r in recs:
        if r["usable"] or not any(i.startswith(("duplicate", "do-not-contact", "already")) for i in r["issues"]):
            for ch in want:
                if ch in r["blocked"]:
                    gaps.append({"type": "contact_data", "account_id": account["account_id"], "contact_id": r["contact_id"], "role": r["role"], "channel": ch, "detail": f"{r['first_name']} {r['last_name']}: {ch} blocked ({r['blocked'][ch]})"})
    engaged_any = any(str(r.get("engaged", "")).strip().lower() == "yes" for r in recs)
    for r in recs:
        if r["usable"] and engaged_any and str(r.get("engaged", "")).strip().lower() != "yes" and r["role"] in needed:
            gaps.append({"type": "engagement", "account_id": account["account_id"], "contact_id": r["contact_id"], "role": r["role"], "detail": f"{r['first_name']} {r['last_name']} ({r['role'].replace('_', ' ')}) has not engaged while others at the account have: give them their own touch"})
    chosen = list(have.values())
    for r in recs:
        if r["usable"] and r not in chosen and len(chosen) < cfg["max_contacts_per_account"] and r["role"] != "end_user":
            chosen.append(r)
    chosen = chosen[: cfg["max_contacts_per_account"]]
    coverage = round(100 * len(have) / len(needed)) if needed else 100
    return {"records": recs, "committee": {"needed": needed, "have": {k: v["contact_id"] for k, v in have.items()}, "coverage": coverage}, "gaps": gaps, "chosen": chosen}
