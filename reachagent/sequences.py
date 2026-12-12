"""Draft the outreach pack (the sender is the account owner from accounts.csv) for each account from the sequence and template files.
Drafts use only fields in the data and the approved messaging file. Anything missing is marked [add: ...]."""
import re
from datetime import timedelta


class _Fill(dict):
    def __missing__(self, key):
        return f"[add: {key}]"


def pillar_for(industry, messaging):
    for p in messaging["pillars"]:
        if industry in p["industries"]:
            return p
    return next((p for p in messaging["pillars"] if not p["industries"]), None)


def tracking(rules, account_id, contact_id, as_of):
    t = rules["tracking"]
    code = f"dm-{account_id}-{contact_id}".lower()
    url = f"{t['base_url']}?utm_source=direct-mail&utm_medium=mail&utm_campaign={t['utm_campaign']}&utm_content={code}"
    return code, url


def build_pack(account, chosen, rules, seqs, templates, messaging, as_of):
    seq = seqs["tier" + account["tier"]]
    pillar = pillar_for(account["industry"], messaging)
    proof = messaging["proof"][0] if messaging.get("proof") else None
    asset = messaging["assets"][0]["name"] if messaging.get("assets") else None
    touches = []
    for c in chosen:
        for t in seq["touches"]:
            ch = t["channel"]
            fields = _Fill(
                first_name=c["first_name"], last_name=c["last_name"], title=c["title"], company=account["company"], industry=account["industry"],
                angle=templates["angles"].get(c["role"], templates["angles"]["other"]),
                pillar=pillar["statement"] if pillar else "[add: pillar]", asset=asset or "[add: asset]",
                proof_claim=proof["claim"] if proof else "[add: approved proof claim]", proof_source=proof["source"] if proof else "[add: proof source]",
                sender_name=account["owner"], sender_title=rules["sender"]["title"], sender_company=rules["sender"]["company"],
                unsubscribe_line=rules["unsubscribe_line"], mail_footer=rules["mail_footer"])
            tpl = templates[t["type"]]
            row = {"account_id": account["account_id"], "company": account["company"], "contact_id": c["contact_id"],
                   "contact": f"{c['first_name']} {c['last_name']}", "role": c["role"], "touch": t["type"], "channel": ch, "day": t["day"],
                   "date": (as_of + timedelta(days=t["day"] - 1)).isoformat(), "status": "ready", "skip_reason": "", "tracking_code": "", "tracking_url": "",
                   "subject": tpl["subject"].format_map(fields), "body": tpl["body"].format_map(fields), "owner": account["owner"]}
            if ch not in c["channels"]:
                row["status"] = "skipped"
                row["skip_reason"] = c["blocked"].get(ch, f"{ch} not available")
            elif ch == "mail":
                row["tracking_code"], row["tracking_url"] = tracking(rules, account["account_id"], c["contact_id"], as_of)
                row["body"] += f"\nQR code and short link: {row['tracking_url']}"
            touches.append(row)
    touches.sort(key=lambda r: (r["day"], r["contact_id"]))
    return {"sequence": seq["name"], "touches": touches}
