"""Lane C: people who showed interest in your company on LinkedIn, matched against your target accounts.

The input is a list a person exports or copies from LinkedIn's own screens (new followers, people who reacted to or commented on a post,
people who viewed a profile). This module never reads LinkedIn and never scrapes it. It matches each person's employer to
accounts.csv, scores the fit, and drafts a short, low-pressure note for a person to approve."""
import difflib
import re

from . import contacts as C, data as D
from .sequences import _Fill, pillar_for

SUFFIX = re.compile(r"\b(inc|llc|ltd|corp|corporation|co|company|group|holdings|plc|gmbh|the)\b")


def norm_company(name):
    s = re.sub(r"[^a-z0-9 ]+", " ", (name or "").lower())
    return re.sub(r"\s+", " ", SUFFIX.sub(" ", s)).strip()


def norm_domain(d):
    d = (d or "").strip().lower()
    return d[4:] if d.startswith("www.") else d


def match_account(sig, accounts, threshold):
    """Return (account, how). how is 'domain', 'name' or 'similar name'. A similar name needs a person to confirm."""
    dom = norm_domain(sig.get("domain"))
    for a in accounts:
        if dom and dom == norm_domain(a["domain"]):
            return a, "domain"
    n = norm_company(sig.get("company"))
    if not n:
        return None, ""
    for a in accounts:
        if n == norm_company(a["company"]):
            return a, "name"
    best, score = None, 0.0
    for a in accounts:
        r = difflib.SequenceMatcher(None, n, norm_company(a["company"])).ratio()
        if r > score:
            best, score = a, r
    if best is not None and score >= threshold:
        return best, "similar name"
    return None, ""


def check_input(rows, rules):
    """Problems with signals.csv, as plain sentences."""
    out, types = [], rules["signals"]["strength"]
    need = ["signal_id", "first_name", "last_name", "title", "company", "domain", "signal_type", "signal_date", "linkedin_url"]
    if rows and set(need) - set(rows[0]):
        return ["signals.csv is missing columns: " + ", ".join(sorted(set(need) - set(rows[0]))) + "."]
    bad = sorted({r["signal_type"] for r in rows if r["signal_type"] not in types})
    if bad:
        out.append("signals.csv: signal_type must be one of " + ", ".join(types) + ". Found: " + ", ".join(bad) + ".")
    if any(D.parse_date(r["signal_date"]) is None for r in rows):
        out.append("signals.csv: signal_date must look like 2026-12-01.")
    return out


def evaluate(signals, data, rules, ctx, messaging, templates, as_of):
    cfg = rules["signals"]
    accounts = data["accounts"]
    known = {}
    for c in data["contacts"]:
        known[(c["account_id"], c["first_name"].strip().lower(), c["last_name"].strip().lower())] = c["contact_id"]
    seen, out = set(), []
    for s in signals:
        key = (s["first_name"].strip().lower(), s["last_name"].strip().lower(), norm_company(s["company"]), s["signal_type"])
        r = {**s, "account_id": "", "tier": "", "owner": "", "match": "", "role": "", "score": 0, "decision": "", "reason": "", "note": "", "draft": None}
        if key in seen:
            r.update(decision="Skip: duplicate", reason="Same person, company and signal already listed")
            out.append(r)
            continue
        seen.add(key)
        acct, how = match_account(s, accounts, cfg["name_match_threshold"])
        if acct is None:
            r.update(decision="Not a target account", reason=f"{s['company']} is not in accounts.csv")
            out.append(r)
            continue
        r.update(account_id=acct["account_id"], tier=acct["tier"], owner=acct["owner"], match=how)
        dom = norm_domain(acct["domain"])
        if dom in ctx["sup_domain"]:
            r.update(decision="Skip: do-not-contact", reason="Domain is on the do-not-contact list: " + ctx["sup_domain"][dom])
            out.append(r)
            continue
        role = C.classify(s["title"], rules)[0]
        days = (as_of - D.parse_date(s["signal_date"])).days if D.parse_date(s["signal_date"]) else 9999
        pts = {"Tier": cfg["tier_points"][acct["tier"]], "Role": cfg["role_points"].get(role, 0), "Signal": cfg["strength"][s["signal_type"]],
               "Recent": cfg["recent_points"] if days <= cfg["recent_days"] else 0}
        r["role"], r["score"] = role, sum(pts.values())
        why = f"Tier {acct['tier']} account ({pts['Tier']}), {role.replace('_', ' ')} ({pts['Role']}), {s['signal_type'].replace('_', ' ')} ({pts['Signal']})"
        why += f", within {cfg['recent_days']} days ({pts['Recent']})" if pts["Recent"] else f", {days} days ago (0)"
        known_id = known.get((acct["account_id"], s["first_name"].strip().lower(), s["last_name"].strip().lower()))
        if known_id:
            r["note"] = f"Already in the account contact list ({known_id}). Use the signal as a reason to go first."
        if how == "similar name":
            r.update(decision="Confirm the account first", reason=f"'{s['company']}' looks like {acct['company']} but the name is not exact. Check the profile, then add the right domain to signals.csv. " + why)
        elif r["score"] >= cfg["reach_score"] and days > cfg["stale_days"]:
            r.update(decision="Watch", reason=why + f". Older than {cfg['stale_days']} days, so too stale to open with. Look again if they do something new.")
        elif r["score"] >= cfg["reach_score"]:
            r.update(decision="Reach out", reason=why)
            r["draft"] = draft(r, acct, rules, templates, messaging, as_of)
        elif r["score"] >= cfg["watch_score"]:
            r.update(decision="Watch", reason=why + ". Not enough yet. Add to a saved list and look again if they do something else.")
        else:
            r.update(decision="No action", reason=why)
        out.append(r)
    order = {"Reach out": 0, "Confirm the account first": 1, "Watch": 2, "No action": 3}
    out.sort(key=lambda x: (order.get(x["decision"], 4), -x["score"], x["signal_id"]))
    return out


def draft(r, acct, rules, templates, messaging, as_of):
    pillar = pillar_for(acct["industry"], messaging)
    asset = next((a["name"] for a in messaging.get("assets", []) if a.get("kind") == "checklist"), None) or (messaging["assets"][0]["name"] if messaging.get("assets") else None)
    fields = _Fill(first_name=r["first_name"], company=acct["company"], industry=acct["industry"],
                   angle=templates["angles"].get(r["role"], templates["angles"]["other"]),
                   pillar=pillar["statement"] if pillar else "[add: pillar]", asset=asset or "[add: asset]",
                   sender_name=acct["owner"], sender_title=rules["sender"]["title"], sender_company=rules["sender"]["company"])
    tpl = templates["signal"][r["signal_type"]]
    return {"account_id": acct["account_id"], "company": acct["company"], "contact_id": r["signal_id"], "contact": f"{r['first_name']} {r['last_name']}",
            "role": r["role"], "touch": "signal_" + r["signal_type"], "channel": "linkedin", "day": 1, "date": as_of.isoformat(), "status": "ready",
            "skip_reason": "", "tracking_code": "", "tracking_url": "", "subject": "", "body": tpl["body"].format_map(fields), "owner": acct["owner"]}
