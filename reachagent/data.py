"""Read the input files. A column map lets you use your own export's column names."""
import csv
import json
import os
from datetime import datetime

REQUIRED = {
    "accounts": ["account_id", "company", "domain", "industry", "region", "tier", "owner"],
    "contacts": ["contact_id", "account_id", "first_name", "last_name", "title", "email", "email_status"],
    "leads": ["lead_id", "email", "first_name", "last_name", "title", "company", "domain", "campaign", "member_status", "fit"],
}
OPTIONAL = ["crm", "suppression", "signals"]


def read_csv(path, colmap=None):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    if colmap:
        rev = {v: k for k, v in colmap.items()}
        rows = [{rev.get(k, k): v for k, v in r.items()} for r in rows]
    return rows


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load(data_dir, colmaps=None):
    colmaps = colmaps or {}
    out = {}
    for name in list(REQUIRED) + OPTIONAL:
        p = os.path.join(data_dir, name + ".csv")
        out[name] = read_csv(p, colmaps.get(name)) if os.path.exists(p) else None
    return out


def load_rules(rules_dir):
    return (load_json(os.path.join(rules_dir, "rules.json")),
            load_json(os.path.join(rules_dir, "sequences.json")),
            load_json(os.path.join(rules_dir, "templates.json")))


def parse_date(s):
    try:
        return datetime.strptime(str(s).strip()[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def norm_email(e):
    return (e or "").strip().lower()


def check(data):
    problems = []
    for name, cols in REQUIRED.items():
        rows = data.get(name)
        if rows is None:
            problems.append(f"{name}.csv is missing.")
        elif rows and set(cols) - set(rows[0]):
            problems.append(f"{name}.csv is missing columns: {', '.join(sorted(set(cols) - set(rows[0])))}.")
    for name in OPTIONAL:
        if data.get(name) is None:
            notes = {"suppression": "nothing is suppressed", "crm": "contacts already owned in the CRM cannot be detected",
                     "signals": "LinkedIn interest signals (followers, post reactions, profile views) are not matched to your target accounts"}
            problems.append(f"NOTE: {name}.csv not found. Without it, {notes[name]}")
    accounts = data.get("accounts") or []
    ids = [a["account_id"] for a in accounts if "account_id" in a]
    if len(ids) != len(set(ids)):
        problems.append("accounts.csv has duplicate account_id values.")
    bad = [a["account_id"] for a in accounts if a.get("tier") not in ("1", "2", "3")]
    if bad:
        problems.append("accounts.csv: tier must be 1, 2 or 3 for " + ", ".join(bad) + ".")
    unknown = {c["account_id"] for c in (data.get("contacts") or [])} - set(ids)
    if unknown:
        problems.append("contacts.csv has account_id values not in accounts.csv: " + ", ".join(sorted(unknown)) + ".")
    bad = [l["lead_id"] for l in (data.get("leads") or []) if l.get("fit") not in ("A", "B", "C")]
    if bad:
        problems.append("leads.csv: fit must be A, B or C for " + ", ".join(bad) + ".")
    return problems


def fatal(problems):
    return [p for p in problems if not p.startswith("NOTE:")]


def num(v, default=0.0):
    try:
        return float(str(v).replace(",", "").strip())
    except (TypeError, ValueError):
        return default
