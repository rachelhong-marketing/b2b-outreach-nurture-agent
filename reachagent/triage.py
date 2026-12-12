"""Lane A: decide where every campaign lead goes: sequence for the SDR, nurture track, hold, or suppress."""
from . import data as D
from . import contacts as C


def build_context(data, rules):
    sup = data.get("suppression") or []
    ctx = {
        "sup_email": {D.norm_email(s["value"]): s.get("reason", "suppressed") for s in sup if s.get("kind") == "email"},
        "sup_domain": {s["value"].strip().lower(): s.get("reason", "suppressed") for s in sup if s.get("kind") == "domain"},
        "crm": {D.norm_email(r["email"]): r for r in (data.get("crm") or [])},
        "accounts_by_domain": {a["domain"].strip().lower(): a for a in data["accounts"]},
    }
    return ctx


def triage(leads, rules, ctx, as_of):
    out = []
    real = set(rules["real_responses"]); confirm = set(rules["needs_confirmation"])
    cap = rules["nurture"]["max_marketing_emails_30d"]
    for l in leads:
        email = D.norm_email(l["email"]); dom = (l.get("domain") or email.split("@")[-1]).strip().lower()
        status = l["member_status"].strip(); fit = l["fit"].strip()
        acct = ctx["accounts_by_domain"].get(dom)
        r = {**l, "decision": "", "reason": "", "stage": rules["stage_map"].get(status, "crawl"),
             "persona": C.classify(l["title"], rules)[0], "priority": "", "sla_hours": "", "also_outreach_lane": "", "flags": []}
        if status in rules["suppress_statuses"]:
            r.update(decision="Suppress", reason=f"Status is {status}: do not send")
        elif email in ctx["sup_email"]:
            r.update(decision="Suppress", reason="Do-not-contact list: " + ctx["sup_email"][email])
        elif dom in ctx["sup_domain"]:
            r.update(decision="Suppress", reason="Suppressed company: " + ctx["sup_domain"][dom])
        elif email in ctx["crm"] and ctx["crm"][email].get("status") in rules["owned_crm_statuses"]:
            row = ctx["crm"][email]
            r.update(decision="Hold: owned in CRM", reason=f"Already {row['status']} with {row.get('owner', 'an owner')}. Tell the owner, do not start a new sequence")
        elif status in real and fit in rules["sdr_fit_grades"]:
            high = status in rules["high_intent_statuses"] or (acct is not None and acct["tier"] in ("1", "2"))
            r.update(decision="SDR", reason=f"Real response ({status}) and fit {fit}", priority="High" if high else "Normal")
            r["sla_hours"] = rules["sla_hours"]["high" if high else "normal"]
        elif status in real:
            r.update(decision="Nurture", reason=f"Real response ({status}) but fit {fit} is below the SDR grades")
        elif status in confirm:
            r.update(decision="Nurture", reason=f"{status} is not yet confirmed as a response")
            r["flags"].append(f"Confirm whether '{status}' should count as a response in your campaign member statuses")
        else:
            r.update(decision="Nurture", reason=f"No real response ({status}). Fit alone does not route to the SDR")
        if r["decision"] == "Nurture" and acct is not None:
            r["also_outreach_lane"] = f"Target account {acct['company']} (tier {acct['tier']}): add to the outreach list"
        if l.get("country", "").strip() in rules["review_countries"] and r["decision"] in ("SDR", "Nurture"):
            r["flags"].append(f"{l['country']}: check consent and lawful basis before any email")
        n30 = int(D.num(l.get("emails_last_30d")))
        r["emails_last_30d"] = n30
        if r["decision"] == "Nurture" and n30 >= cap:
            r["flags"].append(f"Frequency cap reached ({n30} marketing emails in 30 days, cap {cap}): hold sends")
        r["hold_sends"] = any("Frequency cap" in f for f in r["flags"])
        out.append(r)
    return out
