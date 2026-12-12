"""Lane A: assign each nurture lead to a track by stage and persona, and respect the frequency cap."""
from datetime import timedelta

TRACKS = {
    "crawl": {"goal": "Build trust and awareness. Teach, do not sell.", "emails": [
        {"day": 0, "type": "Educational guide on the problem", "cta": "Read the guide"},
        {"day": 7, "type": "Short checklist or template", "cta": "Download the checklist"},
        {"day": 21, "type": "Customer story or data point", "cta": "See how a similar team did it"}]},
    "walk": {"goal": "Help them compare options and see themselves using it.", "emails": [
        {"day": 0, "type": "Comparison or how-it-works piece", "cta": "See how it works"},
        {"day": 10, "type": "Customer story close to their industry", "cta": "Read the story"},
        {"day": 21, "type": "Invite to a webinar or short assessment", "cta": "Take the readiness quiz"}]},
    "run": {"goal": "They are close. Make the next step easy and ask for it.", "emails": [
        {"day": 0, "type": "Next step: short working session offer", "cta": "Pick a time"},
        {"day": 7, "type": "Answers to common objections", "cta": "Read the answers"}]},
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
            "reenter": f"No activity for {n['reenter_after_days']} days: restart at the crawl stage"}
