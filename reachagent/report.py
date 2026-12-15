"""Write the plan for the team."""
TIER = {"1": "Tier 1", "2": "Tier 2", "3": "Tier 3"}


def plan_md(res, rules, as_of):
    t = res["triage"]
    counts = {}
    for r in t:
        counts[r["decision"]] = counts.get(r["decision"], 0) + 1
    L = [f"# Account outreach and nurture plan", "", f"As of {as_of}. Drafts and lists only. A person approves everything before it is sent. Change the rules in `rules/` and run it again.", "",
         "## Lane A: campaign leads", "", "| Decision | Leads |", "|---|---|"]
    for k in ("SDR", "Nurture", "Hold: owned in CRM", "Suppress"):
        L.append(f"| {k} | {counts.get(k, 0)} |")
    L += ["", "Only a real response routes a lead to an SDR, and only when fit is A or B. Fit alone never routes.", ""]
    sdr = [r for r in t if r["decision"] == "SDR"]
    if sdr:
        L += ["### Send to the SDR queue", "", "| Lead | Company | Priority | Respond within | Why |", "|---|---|---|---|---|"]
        for r in sorted(sdr, key=lambda r: (r["priority"] != "High", r["lead_id"])):
            L.append(f"| {r['first_name']} {r['last_name']} | {r['company']} | {r['priority']} | {r['sla_hours']} hours | {r['reason']} |")
        L.append("")
    for dec, head in (("Hold: owned in CRM", "Hold: tell the owner"), ("Suppress", "Suppress")):
        rs = [r for r in t if r["decision"] == dec]
        if rs:
            L += [f"### {head}", ""] + [f"- {r['first_name']} {r['last_name']} ({r['company']}): {r['reason']}" for r in rs] + [""]
    nur = res["nurture"]
    L += ["### Nurture", "", "| Lead | Track | First send | Notes |", "|---|---|---|---|"]
    byid = {r["lead_id"]: r for r in t}
    for n in nur:
        r = byid[n["lead_id"]]
        notes = "; ".join(([r["also_outreach_lane"]] if r["also_outreach_lane"] else []) + r["flags"])
        L.append(f"| {r['first_name']} {r['last_name']} | {n['track']} | {n['first_send']}{' (held)' if n['hold_sends'] else ''} | {notes} |")
    L += ["", "## Lane B: target accounts", "", "| Account | Tier | Committee coverage | Contacts to use | Touches ready | Touches skipped | Gaps |", "|---|---|---|---|---|---|---|"]
    for a in res["accounts"]:
        tt = a["pack"]["touches"]
        L.append(f"| {a['account']['company']} | {a['account']['tier']} | {a['analysis']['committee']['coverage']}% | {len(a['analysis']['chosen'])} | {sum(1 for x in tt if x['status'] == 'ready')} | {sum(1 for x in tt if x['status'] == 'skipped')} | {len(a['analysis']['gaps'])} |")
    L += ["", "### Gaps and what to do", ""]
    kinds = {"role": "Role gaps (who is missing)", "contact_data": "Contact-data gaps (cannot reach them)", "quality": "Quality gaps (do not use yet)", "engagement": "Engagement gaps (known but silent)"}
    for a in res["accounts"]:
        if not a["analysis"]["gaps"]:
            continue
        L += [f"**{a['account']['company']}** (Tier {a['account']['tier']}, owner {a['account']['owner']})", ""]
        for k, label in kinds.items():
            gs = [g for g in a["analysis"]["gaps"] if g["type"] == k]
            if gs:
                L += [f"- *{label}*"] + [f"  - {g['detail']}" for g in gs]
        for rg in [g for g in a["analysis"]["gaps"] if g["type"] == "role"]:
            L += ["", "```text", a["recipes"][rg["role"]], "```"]
        L.append("")
    L += signals_md(res.get("signals") or [])
    fails = [f for f in res["findings"] if f["severity"] == "fail"]
    warns = [f for f in res["findings"] if f["severity"] == "warn"]
    L += ["## Pre-send checks", "", f"{len(fails)} problems to fix and {len(warns)} warnings across {sum(len(a['pack']['touches']) for a in res['accounts'])} drafted touches.", ""]
    for f in fails + warns:
        L.append(f"- **{f['severity'].upper()}** {f['company']}, {f['contact']}, {f['touch']}: {f['message']}")
    L += ["", "## Limits", "",
          "- Title matching is a first guess. People review the role for each contact, especially the ones marked ambiguous.",
          "- Data quality comes from your export. The tool flags stale and invalid data, it cannot check that an email is real. Verify in ZoomInfo or Clay.",
          "- Platform limits and privacy rules change and vary by country. The checks are reminders, not legal advice.",
          "- Drafts use fill-in templates. Edit them in your own voice before they go out.", ""]
    return "\n".join(L)


def packs_md(a):
    acct = a["account"]; tt = a["pack"]["touches"]
    L = [f"# Outreach pack: {acct['company']}", "", f"Tier {acct['tier']}. Owner: {acct['owner']}. {a['pack']['sequence']}.", "", f"Committee coverage: {a['analysis']['committee']['coverage']}%.", ""]
    for c in a["analysis"]["chosen"]:
        L += [f"## {c['first_name']} {c['last_name']}, {c['title']} ({c['role'].replace('_', ' ')})", "", f"Channels available: {', '.join(c['channels'])}.", ""]
        for t in [x for x in tt if x["contact_id"] == c["contact_id"]]:
            head = f"**Day {t['day']} ({t['date']}), {t['channel']}: {t['touch'].replace('_', ' ')}**"
            if t["status"] == "skipped":
                L += [head, f"Skipped: {t['skip_reason']}.", ""]
                continue
            L += [head, "", *(["Subject: " + t["subject"], ""] if t["subject"] else []), t["body"], ""]
    return "\n".join(L)


def tracks_md(rules):
    from .nurture import TRACKS
    n = rules["nurture"]
    L = ["# Nurture tracks", "", "Three stages, each split by persona (economic buyer, technical evaluator, champion, end user). Stage comes from the campaign member status. Edit `reachagent/nurture.py` to change the emails.", "",
         f"Rules for every track: no more than {n['max_marketing_emails_30d']} marketing emails in 30 days across all programs, at least {n['min_days_between_emails']} days between nurture emails, and a stop on unsubscribe, hard bounce or do-not-contact.", ""]
    for stage, t in TRACKS.items():
        L += [f"## {stage.capitalize()}", "", t["goal"], "", "| Day | Email | Call to action |", "|---|---|---|"] + [f"| {e['day']} | {e['type']} | {e['cta']} |" for e in t["emails"]] + [""]
    L += ["## When a lead leaves a track", "", "- **To the SDR:** a real response and fit A or B, or a real response at a Tier 1 or Tier 2 account.", "- **Removed:** unsubscribe, hard bounce or do-not-contact.", f"- **Restart:** no activity for {n['reenter_after_days']} days, back to the learn stage.", ""]
    return "\n".join(L)


def nurture_emails_md(drafts, rules):
    n = rules["nurture"]
    L = ["# Nurture email drafts", "",
         "One draft per email in each track that has leads in it. Each draft uses the merge tag " + f"`{n['first_name_tag']}` for the first name and `{n['unsubscribe_tag']}` for the unsubscribe link. "
         "Swap them for your email platform's syntax. Facts come only from the approved messaging file. A person edits and approves every email before it goes out. Send days and spacing follow the track, and the frequency cap still applies.", ""]
    cur = None
    for d in drafts:
        if d["track"] != cur:
            cur = d["track"]
            L += [f"## {cur}", ""]
        L += [f"### Email {d['step']}, day {d['day']}: {d['type']}", f"Call to action: {d['cta']}", "", f"Subject: {d['subject']}", "", d["body"], ""]
    return "\n".join(L)


def signals_md(rows):
    """Lane C section: LinkedIn interest signals matched to target accounts."""
    if not rows:
        return []
    L = ["", "## Lane C: LinkedIn interest signals", "",
         "People who followed the company, reacted to or commented on a post, or viewed a profile, matched to your target accounts. "
         "The list comes from LinkedIn's own screens, exported or copied by a person. Nothing here reads or scrapes LinkedIn.", ""]
    counts = {}
    for r in rows:
        counts[r["decision"]] = counts.get(r["decision"], 0) + 1
    L += ["| Decision | People |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(counts.items())] + [""]
    reach = [r for r in rows if r["decision"] == "Reach out"]
    if reach:
        L += ["### Reach out", ""]
        for r in reach:
            L += [f"**{r['first_name']} {r['last_name']}**, {r['title']}, {r['company']} (Tier {r['tier']}, owner {r['owner']}). Score {r['score']}.", "",
                  f"Why: {r['reason']}.", ""]
            if r["note"]:
                L += [f"Note: {r['note']}", ""]
            L += ["```text", r["draft"]["body"], "```", ""]
    for dec, head in (("Confirm the account first", "Confirm the account first"), ("Watch", "Watch"), ("No action", "No action"),
                      ("Not a target account", "Not a target account"), ("Skip: do-not-contact", "Skipped: do-not-contact"), ("Skip: duplicate", "Skipped: duplicate")):
        rs = [r for r in rows if r["decision"] == dec]
        if rs:
            L += [f"### {head}", ""] + [f"- {r['first_name']} {r['last_name']} ({r['company']}): {r['reason']}" for r in rs] + [""]
    return L
