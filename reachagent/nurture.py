"""Lane A: assign each nurture lead to a track by stage and persona, and respect the frequency cap."""
from datetime import timedelta

from .sequences import _Fill, pillar_for

TRACKS = {
    "learn": {"goal": "Build trust and awareness. Teach, do not sell.", "emails": [
        {"day": 0, "type": "Educational guide on the problem", "template": "learn_guide", "cta": "Read the guide"},
        {"day": 7, "type": "Short checklist or template", "template": "learn_checklist", "cta": "Download the checklist"},
        {"day": 21, "type": "Customer story or data point", "template": "learn_story", "cta": "See how a similar team did it"}]},
    "compare": {"goal": "Help them compare options and see themselves using it.", "emails": [
        {"day": 0, "type": "Comparison or how-it-works piece", "template": "compare_how_it_works", "cta": "See how it works"},
        {"day": 10, "type": "Customer story close to their industry", "template": "compare_story", "cta": "Read the story"},
        {"day": 21, "type": "Invite to a webinar or short assessment", "template": "compare_check", "cta": "Take the health check"}]},
    "decide": {"goal": "They are close. Make the next step easy and ask for it.", "emails": [
        {"day": 0, "type": "Next step: short working session offer", "template": "decide_session", "cta": "Pick a time"},
        {"day": 7, "type": "Answers to common objections", "template": "decide_objections", "cta": "Read the answers"}]},
}


def assign(lead, rules, as_of):
    n = rules["nurture"]
    track = f"{lead['stage']}-{lead['persona']}"
    start = as_of
    held = lead.get("hold_sends", False)
    if held:
        start = as_of + timedelta(days=n["min_days_between_emails"])
    sched = []
    prev = None
    for e in TRACKS[lead["stage"]]["emails"]:
        d = start + timedelta(days=e["day"])
        if prev is not None and (d - prev).days < n["min_days_between_emails"]:
            d = prev + timedelta(days=n["min_days_between_emails"])
        sched.append({**e, "send_date": d.isoformat()})
        prev = d
    return {"lead_id": lead["lead_id"], "email": lead["email"], "track": track, "stage": lead["stage"], "persona": lead["persona"],
            "hold_sends": held, "first_send": sched[0]["send_date"], "schedule": sched,
            "exit_to_sdr": "Real response and fit A or B, or a real response at a Tier 1 or Tier 2 account",
            "exit_remove": "Unsubscribe, hard bounce or do-not-contact",
            "reenter": f"No activity for {n['reenter_after_days']} days: restart at the learn stage"}


def draft_emails(pairs, rules, templates, messaging):
    """Write the email copy for each (stage, persona) track in use. Each email uses a merge tag for the first name, so one draft serves every lead on the track.
    Only the approved messaging file is used. Anything missing is marked [add: ...]."""
    n = rules["nurture"]
    pillar = pillar_for("", messaging)
    proof = messaging["proof"][0] if messaging.get("proof") else {}
    assets = {a.get("kind"): a["name"] for a in messaging.get("assets", [])}
    footer = n["footer"].format(unsubscribe_tag=n["unsubscribe_tag"], mail_footer=rules["mail_footer"])
    rows = []
    for stage, persona in sorted(pairs, key=lambda x: (["learn", "compare", "decide"].index(x[0]), x[1])):
        for i, e in enumerate(TRACKS[stage]["emails"], start=1):
            tpl = templates["nurture"][e["template"]]
            fields = _Fill(first_name=n["first_name_tag"], angle=templates["angles"].get(persona, templates["angles"]["other"]),
                           pillar=pillar["statement"] if pillar else "[add: pillar]",
                           proof_claim=proof.get("claim", "[add: approved proof claim]"), proof_source=proof.get("source", "[add: proof source]"),
                           proof_link=proof.get("link", "[add: proof_link]"), booking_url=n["booking_url"],
                           nurture_sender=n["sender_name"], nurture_footer=footer,
                           **{"asset_" + k: v for k, v in assets.items()})
            rows.append({"track": f"{stage}-{persona}", "stage": stage, "persona": persona, "step": i, "day": e["day"], "type": e["type"], "cta": e["cta"],
                         "template": e["template"], "subject": tpl["subject"].format_map(fields), "body": tpl["body"].format_map(fields),
                         "channel": "email", "touch": "nurture_" + e["template"], "status": "ready", "tracking_url": ""})
    return rows
