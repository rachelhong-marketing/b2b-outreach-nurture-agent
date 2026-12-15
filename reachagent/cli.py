import argparse
import os
import shutil
import sys
from datetime import date

from . import checks, contacts, data as D, exports, nurture, recipes, report, sequences, signals, triage

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = os.path.join(HERE, "..", "rules")
DATA = os.path.join(HERE, "..", "sample-data")


def run(data_dir, out, as_of, rules_dir=RULES, colmaps=None, messaging_path=None):
    data = D.load(data_dir, colmaps)
    problems = D.fatal(D.check(data))
    if problems:
        raise SystemExit("Fix the input files first:\n- " + "\n- ".join(problems))
    rules, seqs, templates = D.load_rules(rules_dir)
    messaging = D.load_json(messaging_path or os.path.join(data_dir, "messaging.json"))
    ctx = triage.build_context(data, rules)
    t = triage.triage(data["leads"], rules, ctx, as_of)
    nur = [nurture.assign(r, rules, as_of) for r in t if r["decision"] == "Nurture"]
    ndrafts = nurture.draft_emails({(n["stage"], n["persona"]) for n in nur}, rules, templates, messaging)
    by_acct = {}
    for c in data["contacts"]:
        by_acct.setdefault(c["account_id"], []).append(c)
    accounts, all_touches, findings, lookup_rows, enrich_rows, contacts_by_id = [], [], [], [], [], {}
    for acct in sorted(data["accounts"], key=lambda a: (a["tier"], a["account_id"])):
        an = contacts.analyze(acct, by_acct.get(acct["account_id"], []), rules, ctx, as_of)
        pack = sequences.build_pack(acct, an["chosen"], rules, seqs, templates, messaging, as_of)
        for r in an["records"]:
            contacts_by_id[r["contact_id"]] = r
        rec = {g["role"]: recipes.salesnav_text(acct, g["role"], rules) for g in an["gaps"] if g["type"] == "role"}
        for g in an["gaps"]:
            if g["type"] == "role":
                lookup_rows.append(recipes.lookup(acct, g["role"], rules))
            if g["type"] == "contact_data":
                c = contacts_by_id[g["contact_id"]]
                enrich_rows.append([acct["account_id"], acct["company"], g["contact_id"], f"{c['first_name']} {c['last_name']}", g["channel"], c["blocked"].get(g["channel"], "")])
        for tch in pack["touches"]:
            tch["sequence"] = pack["sequence"]
            c = contacts_by_id[tch["contact_id"]]
            for sev, msg in checks.check_touch(tch, rules, messaging, c.get("country", "")):
                findings.append({"severity": sev, "company": acct["company"], "contact": tch["contact"], "touch": tch["touch"], "message": msg})
        all_touches += pack["touches"]
        accounts.append({"account": acct, "analysis": an, "pack": pack, "recipes": rec})
    for d in ndrafts:
        for sev, msg in checks.check_touch(d, rules, messaging):
            findings.append({"severity": sev, "company": "Nurture", "contact": d["track"], "touch": d["touch"], "message": msg})
    sig_rows = []
    if data.get("signals"):
        bad = signals.check_input(data["signals"], rules)
        if bad:
            raise SystemExit("Fix the input files first:\n- " + "\n- ".join(bad))
        sig_rows = signals.evaluate(data["signals"], data, rules, ctx, messaging, templates, as_of)
        for r in sig_rows:
            if r["draft"]:
                for sev, msg in checks.check_touch(r["draft"], rules, messaging):
                    findings.append({"severity": sev, "company": r["company"], "contact": r["draft"]["contact"], "touch": r["draft"]["touch"], "message": msg})
    res = {"triage": t, "nurture": nur, "nurture_drafts": ndrafts, "accounts": accounts, "findings": findings, "signals": sig_rows}
    os.makedirs(os.path.join(out, "packs"), exist_ok=True)
    with open(os.path.join(out, "reach-plan.md"), "w", encoding="utf-8") as fh:
        fh.write(report.plan_md(res, rules, as_of))
    for a in accounts:
        with open(os.path.join(out, "packs", a["account"]["account_id"] + ".md"), "w", encoding="utf-8") as fh:
            fh.write(report.packs_md(a))
    with open(os.path.join(out, "nurture-tracks.md"), "w", encoding="utf-8") as fh:
        fh.write(report.tracks_md(rules))
    with open(os.path.join(out, "nurture-emails.md"), "w", encoding="utf-8") as fh:
        fh.write(report.nurture_emails_md(ndrafts, rules))
    exports.write_csv(os.path.join(out, "exports", "nurture-email-copy.csv"), ["track", "step", "send_day", "email", "call_to_action", "subject", "body"],
                      [[d["track"], d["step"], d["day"], d["type"], d["cta"], d["subject"], d["body"]] for d in ndrafts])
    if sig_rows:
        exports.write_csv(os.path.join(out, "exports", "signal-outreach.csv"),
                          ["signal_id", "name", "title", "company", "account_id", "tier", "owner", "linkedin_url", "decision", "score", "reason", "note", "draft_message"],
                          [[r["signal_id"], f"{r['first_name']} {r['last_name']}", r["title"], r["company"], r["account_id"], r["tier"], r["owner"], r["linkedin_url"],
                            r["decision"], r["score"], r["reason"], r["note"], r["draft"]["body"] if r["draft"] else ""] for r in sig_rows])
    exports.sequence_import(os.path.join(out, "exports", "sequence-import.csv"), all_touches, contacts_by_id)
    exports.mailing_list(os.path.join(out, "exports", "direct-mail-list.csv"), all_touches, contacts_by_id)
    exports.lookups(os.path.join(out, "exports", "contact-lookups.csv"), lookup_rows)
    exports.enrichment(os.path.join(out, "exports", "enrichment-requests.csv"), enrich_rows)
    exports.account_list(os.path.join(out, "exports", "salesnav-account-list.csv"), [a["account"] for a in accounts])
    exports.write_csv(os.path.join(out, "exports", "nurture-assignments.csv"), ["lead_id", "email", "track", "first_send", "held"],
                      [[n["lead_id"], n["email"], n["track"], n["first_send"], "yes" if n["hold_sends"] else ""] for n in nur])
    exports.write_csv(os.path.join(out, "exports", "sdr-queue.csv"), ["lead_id", "email", "name", "company", "priority", "respond_within_hours", "reason"],
                      [[r["lead_id"], r["email"], f"{r['first_name']} {r['last_name']}", r["company"], r["priority"], r["sla_hours"], r["reason"]] for r in t if r["decision"] == "SDR"])
    exports.write_csv(os.path.join(out, "exports", "dispositions.csv"), ["disposition"], [[d] for d in rules["dispositions"]])
    exports.write_csv(os.path.join(out, "exports", "tracking-sheet.csv"), ["account_id", "contact_id", "touch", "channel", "date", "status", "tracking_code", "reply", "meeting_booked", "disposition"],
                      [[x["account_id"], x["contact_id"], x["touch"], x["channel"], x["date"], x["status"], x["tracking_code"], "", "", ""] for x in all_touches])
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(prog="reachagent", description="Account outreach and lead nurture agent.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="check the input files")
    c.add_argument("--data", required=True)
    r = sub.add_parser("run", help="triage leads, find contact gaps, draft packs, write exports")
    r.add_argument("--data", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--as-of")
    r.add_argument("--rules", default=RULES)
    args = ap.parse_args(argv)
    if args.cmd == "check":
        problems = D.check(D.load(args.data))
        print("\n".join(problems) if problems else "Input files look fine.")
        sys.exit(1 if D.fatal(problems) else 0)
    res = run(args.data, args.out, date.fromisoformat(args.as_of) if args.as_of else date.today(), args.rules)
    c = {}
    for x in res["triage"]:
        c[x["decision"]] = c.get(x["decision"], 0) + 1
    f = sum(1 for x in res["findings"] if x["severity"] == "fail")
    if res["signals"]:
        sc = {}
        for x in res["signals"]:
            sc[x["decision"]] = sc.get(x["decision"], 0) + 1
        print("LinkedIn signals: " + ", ".join(f"{k} {v}" for k, v in sorted(sc.items())) + ".")
    print("Wrote " + args.out + ". Leads: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())) + f". Drafts with problems: {f}.")
