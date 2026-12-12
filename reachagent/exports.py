"""Write the files other tools and teams need. Check each tool's current import template before uploading."""
import csv
import os


def write_csv(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


def sequence_import(path, touches, contacts_by_id):
    """One row per contact for a sales engagement tool. Messages are in the pack, not here."""
    seen, rows = set(), []
    for t in touches:
        if t["contact_id"] in seen:
            continue
        seen.add(t["contact_id"])
        c = contacts_by_id[t["contact_id"]]
        rows.append([c["first_name"], c["last_name"], c["title"], c["email"] if "email" in c["channels"] else "", c.get("linkedin_url", ""), c.get("phone", ""), t["company"], t["role"], t["owner"], t["sequence"]])
    write_csv(path, ["first_name", "last_name", "title", "email", "linkedin_url", "phone", "company", "role", "owner", "sequence_name"], rows)


def mailing_list(path, touches, contacts_by_id):
    rows, seen = [], set()
    for t in touches:
        if t["channel"] != "mail" or t["status"] != "ready":
            continue
        c = contacts_by_id[t["contact_id"]]
        key = (c["mail_street"].strip().lower(), c["mail_zip"].strip()[:5])
        if key in seen:
            continue
        seen.add(key)
        rows.append([f"{c['first_name']} {c['last_name']}", c["title"], t["company"], c["mail_street"].strip().title(), c["mail_city"].strip().title(), c["mail_state"].strip().upper(), c["mail_zip"].strip()[:5], t["tracking_code"], t["tracking_url"]])
    write_csv(path, ["name", "title", "company", "street", "city", "state", "zip", "tracking_code", "tracking_url"], rows)


def lookups(path, gaps_with_specs):
    write_csv(path, ["account_id", "company", "domain", "role", "title_keywords", "seniority", "department", "exclude_titles", "location"],
              [[g[k] for k in ("account_id", "company", "domain", "role", "title_keywords", "seniority", "department", "exclude_titles", "location")] for g in gaps_with_specs])


def enrichment(path, rows):
    write_csv(path, ["account_id", "company", "contact_id", "contact", "missing", "reason"], rows)


def account_list(path, accounts):
    write_csv(path, ["company", "domain", "industry", "tier", "owner"], [[a["company"], a["domain"], a["industry"], a["tier"], a["owner"]] for a in accounts])
