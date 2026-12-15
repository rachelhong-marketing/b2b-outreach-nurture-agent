import copy
from shutil import copy as shutil_copy
import os
import sys
import tempfile
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from reachagent import checks, cli, contacts, data as D, nurture, recipes, sequences, signals, triage  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(ROOT, "sample-data")
AS_OF = date(2026, 12, 12)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class Setup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = D.load(DATA)
        cls.rules, cls.seqs, cls.templates = D.load_rules(os.path.join(ROOT, "rules"))
        cls.messaging = D.load_json(os.path.join(DATA, "messaging.json"))
        cls.ctx = triage.build_context(cls.data, cls.rules)
        cls.leads = {l["lead_id"]: l for l in triage.triage(cls.data["leads"], cls.rules, cls.ctx, AS_OF)}
        cls.by_acct = {}
        for c in cls.data["contacts"]:
            cls.by_acct.setdefault(c["account_id"], []).append(c)
        cls.accts = {a["account_id"]: a for a in cls.data["accounts"]}

    def analyze(self, aid):
        return contacts.analyze(self.accts[aid], self.by_acct[aid], self.rules, self.ctx, AS_OF)


class Triage(Setup):
    def test_real_response_with_good_fit_goes_to_sdr(self):
        self.assertEqual(self.leads["L001"]["decision"], "SDR")
        self.assertEqual(self.leads["L001"]["priority"], "High")

    def test_fit_alone_never_routes_to_sdr(self):
        self.assertEqual(self.leads["L003"]["decision"], "Nurture")  # fit A, only "Sent"
        self.assertEqual(self.leads["L005"]["decision"], "Nurture")  # fit B, only "Opened"

    def test_poor_fit_responder_is_nurtured(self):
        self.assertEqual(self.leads["L006"]["decision"], "Nurture")

    def test_suppression_beats_everything(self):
        for lid in ("L008", "L009", "L010", "L017", "L018"):
            self.assertEqual(self.leads[lid]["decision"], "Suppress", lid)

    def test_owned_in_crm_is_held(self):
        self.assertEqual(self.leads["L011"]["decision"], "Hold: owned in CRM")

    def test_unconfirmed_click_is_flagged(self):
        self.assertEqual(self.leads["L013"]["decision"], "Nurture")
        self.assertTrue(any("Confirm" in f for f in self.leads["L013"]["flags"]))

    def test_target_account_nurture_lead_joins_outreach_lane(self):
        self.assertIn("Cobalt Ridge", self.leads["L004"]["also_outreach_lane"])

    def test_frequency_cap_holds_sends(self):
        self.assertTrue(self.leads["L015"]["hold_sends"])
        n = nurture.assign(self.leads["L015"], self.rules, AS_OF)
        self.assertGreater(n["first_send"], AS_OF.isoformat())

    def test_nurture_emails_are_spaced(self):
        n = nurture.assign(self.leads["L003"], self.rules, AS_OF)
        dates = [date.fromisoformat(e["send_date"]) for e in n["schedule"]]
        self.assertTrue(all((b - a).days >= 7 for a, b in zip(dates, dates[1:])))

    def test_country_flag(self):
        self.assertTrue(any("Germany" in f for f in self.leads["L012"]["flags"]))


class Contacts(Setup):
    def test_title_roles(self):
        r = self.rules
        self.assertEqual(contacts.classify("Chief Data Officer", r)[0], "economic_buyer")
        self.assertEqual(contacts.classify("Head of Marketing Operations", r)[0], "champion")
        self.assertEqual(contacts.classify("CRM Administrator", r)[0], "technical_evaluator")
        self.assertEqual(contacts.classify("Owner", r)[0], "end_user")

    def test_ambiguous_title_is_flagged(self):
        role, amb, matched = contacts.classify("VP Engineering", self.rules)
        self.assertTrue(amb)
        self.assertIn("economic_buyer", matched)

    def test_role_gap_found(self):
        gaps = self.analyze("A002")["gaps"]
        self.assertTrue(any(g["type"] == "role" and g["role"] == "technical_evaluator" for g in gaps))
        self.assertEqual(self.analyze("A002")["committee"]["coverage"], 67)

    def test_stale_contact_is_a_quality_and_role_gap(self):
        gaps = self.analyze("A003")["gaps"]
        self.assertTrue(any(g["type"] == "quality" and "re-verify" in g["detail"] for g in gaps))
        self.assertTrue(any(g["type"] == "role" and g["role"] == "economic_buyer" for g in gaps))

    def test_duplicate_caught_by_email_case(self):
        gaps = self.analyze("A003")["gaps"]
        self.assertTrue(any("duplicate of C006" in g["detail"] for g in gaps))

    def test_generic_and_invalid_emails_block_email(self):
        recs = {r["contact_id"]: r for r in self.analyze("A001")["records"]}
        self.assertEqual(recs["C004"]["blocked"]["email"], "generic address")
        self.assertIn("invalid", recs["C005"]["blocked"]["email"])

    def test_missing_address_blocks_mail_only(self):
        recs = {r["contact_id"]: r for r in self.analyze("A001")["records"]}
        self.assertIn("mail", recs["C003"]["blocked"])
        self.assertIn("email", recs["C003"]["channels"])

    def test_crm_owned_and_dnc_not_used(self):
        a8 = self.analyze("A008")
        self.assertNotIn("C011", [c["contact_id"] for c in a8["chosen"]])
        a5 = self.analyze("A005")
        self.assertNotIn("C017", [c["contact_id"] for c in a5["chosen"]])

    def test_engagement_gap(self):
        gaps = self.analyze("A008")["gaps"]
        self.assertTrue(any(g["type"] == "engagement" and g["contact_id"] == "C010" for g in gaps))

    def test_tier3_needs_only_a_champion(self):
        self.assertEqual(self.analyze("A007")["committee"]["coverage"], 100)

    def test_recipe_has_company_titles_and_caveat(self):
        txt = recipes.salesnav_text(self.accts["A002"], "technical_evaluator", self.rules)
        self.assertIn("Brightmoor Insurance", txt)
        self.assertIn("CRM Administrator", txt)
        self.assertIn("vary", txt)


class Sequences(Setup):
    def pack(self, aid):
        an = self.analyze(aid)
        return sequences.build_pack(self.accts[aid], an["chosen"], self.rules, self.seqs, self.templates, self.messaging, AS_OF), an

    def test_tier1_has_direct_mail_and_tier2_does_not(self):
        p1, _ = self.pack("A002")
        p2, _ = self.pack("A004")
        self.assertTrue(any(t["channel"] == "mail" for t in p1["touches"]))
        self.assertFalse(any(t["channel"] == "mail" for t in p2["touches"]))

    def test_blocked_channel_touch_is_skipped_with_reason(self):
        p, _ = self.pack("A001")
        t = [x for x in p["touches"] if x["contact_id"] == "C004" and x["channel"] == "email"]
        self.assertTrue(t and all(x["status"] == "skipped" and "generic" in x["skip_reason"] for x in t))

    def test_direct_mail_has_tracking_code_and_utm(self):
        p, _ = self.pack("A002")
        m = [x for x in p["touches"] if x["channel"] == "mail" and x["status"] == "ready"][0]
        self.assertTrue(m["tracking_code"].startswith("dm-a002-"))
        self.assertIn("utm_content=" + m["tracking_code"], m["tracking_url"])

    def test_drafts_use_only_approved_proof(self):
        p, _ = self.pack("A002")
        proof = [x for x in p["touches"] if x["touch"] == "email_proof"][0]
        self.assertIn("12% duplicates", proof["body"])

    def test_missing_fields_are_marked_not_invented(self):
        msg = copy.deepcopy(self.messaging)
        msg["proof"] = []
        an = self.analyze("A002")
        p = sequences.build_pack(self.accts["A002"], an["chosen"], self.rules, self.seqs, self.templates, msg, AS_OF)
        proof = [x for x in p["touches"] if x["touch"] == "email_proof"][0]
        self.assertIn("[add:", proof["body"])
        self.assertTrue(any(s == "fail" for s, _ in checks.check_touch(proof, self.rules, msg)))

    def test_sender_is_the_account_owner(self):
        p, _ = self.pack("A002")
        self.assertIn("Dana Owner", p["touches"][0]["body"])


class Checks(Setup):
    def touch(self, **kw):
        base = {"subject": "Hello", "body": "Hi.\n\n" + self.rules["unsubscribe_line"], "channel": "email", "touch": "email_intro", "status": "ready", "day": 1, "tracking_url": ""}
        base.update(kw)
        return base

    def sev(self, t, country=""):
        return [(s, m) for s, m in checks.check_touch(t, self.rules, self.messaging, country)]

    def test_clean_email_passes(self):
        self.assertEqual(self.sev(self.touch()), [])

    def test_missing_opt_out_fails(self):
        self.assertTrue(any("opt-out" in m for s, m in self.sev(self.touch(body="Hi."))))

    def test_banned_phrase_fails(self):
        self.assertTrue(any("guarantee" in m for s, m in self.sev(self.touch(body="We guarantee it. " + self.rules["unsubscribe_line"]))))

    def test_unapproved_number_fails_and_approved_passes(self):
        bad = self.touch(body="We cut costs 40%. " + self.rules["unsubscribe_line"])
        good = self.touch(body="We found 12% duplicates. " + self.rules["unsubscribe_line"])
        self.assertTrue(any("40%" in m for s, m in self.sev(bad)))
        self.assertFalse(any("12%" in m for s, m in self.sev(good)))

    def test_plain_durations_are_not_flagged(self):
        t = self.touch(body="Can we talk for 20 minutes? " + self.rules["unsubscribe_line"])
        self.assertEqual(self.sev(t), [])

    def test_linkedin_note_length(self):
        t = self.touch(channel="linkedin", touch="linkedin_connect", subject="", body="x" * 301)
        self.assertTrue(any("characters" in m for s, m in self.sev(t)))

    def test_country_warning(self):
        self.assertTrue(any("Germany" in m for s, m in self.sev(self.touch(), "Germany")))


class NurtureCopy(Setup):
    def drafts(self, messaging=None, pairs=None):
        pairs = pairs or {("learn", "champion"), ("compare", "economic_buyer"), ("decide", "technical_evaluator")}
        return nurture.draft_emails(pairs, self.rules, self.templates, messaging or self.messaging)

    def test_every_email_in_each_track_is_drafted(self):
        d = self.drafts()
        self.assertEqual(len(d), 3 + 3 + 2)
        self.assertEqual([x["step"] for x in d if x["track"] == "decide-technical_evaluator"], [1, 2])

    def test_sample_drafts_pass_the_pre_send_checks(self):
        for x in self.drafts():
            self.assertEqual([m for sev, m in checks.check_touch(x, self.rules, self.messaging) if sev == "fail"], [], x["track"])

    def test_copy_uses_merge_tags_and_the_persona_angle(self):
        d = self.drafts()
        self.assertTrue(all("{{first_name}}" in x["body"] and "{{unsubscribe_link}}" in x["body"] for x in d))
        self.assertIn(self.templates["angles"]["champion"], next(x for x in d if x["track"] == "learn-champion")["body"])

    def test_missing_asset_is_marked_not_invented(self):
        m = copy.deepcopy(self.messaging)
        m["assets"] = [a for a in m["assets"] if a["kind"] != "check"]
        quiz = next(x for x in self.drafts(m) if x["template"] == "compare_check")
        self.assertIn("[add: asset_check]", quiz["body"])
        self.assertTrue(any("placeholder" in msg for sev, msg in checks.check_touch(quiz, self.rules, m)))

    def test_missing_footer_or_unsubscribe_fails(self):
        x = dict(self.drafts()[0])
        x["body"] = "Hi {{first_name}}, hello."
        msgs = [m for sev, m in checks.check_touch(x, self.rules, self.messaging)]
        self.assertIn("No unsubscribe link", msgs)
        self.assertIn("No postal address footer", msgs)

    def test_unapproved_number_in_copy_fails(self):
        x = dict(self.drafts()[0])
        x["body"] += " Cut costs by 40%."
        self.assertTrue(any("40%" in m for sev, m in checks.check_touch(x, self.rules, self.messaging)))

    def test_every_track_email_has_a_template(self):
        for st in nurture.TRACKS.values():
            for e in st["emails"]:
                self.assertIn(e["template"], self.templates["nurture"])


class Signals(Setup):
    def run_signals(self, rows=None, rules=None):
        rows = rows if rows is not None else self.data["signals"]
        return {r["signal_id"]: r for r in signals.evaluate(rows, self.data, rules or self.rules, self.ctx, self.messaging, self.templates, AS_OF)}

    def test_senior_person_at_tier_1_with_fresh_signal_is_reached(self):
        r = self.run_signals()["S001"]
        self.assertEqual(r["decision"], "Reach out")
        self.assertEqual(r["account_id"], "A001")
        self.assertIn("checklist", r["draft"]["body"])

    def test_non_target_company_is_not_drafted(self):
        r = self.run_signals()["S007"]
        self.assertEqual(r["decision"], "Not a target account")
        self.assertIsNone(r["draft"])

    def test_similar_name_needs_a_person_to_confirm(self):
        r = self.run_signals()["S006"]
        self.assertEqual(r["decision"], "Confirm the account first")
        self.assertEqual(r["account_id"], "A003")
        self.assertIsNone(r["draft"])

    def test_old_signal_is_watched_not_opened_with(self):
        self.assertEqual(self.run_signals()["S008"]["decision"], "Watch")

    def test_duplicate_rows_are_skipped(self):
        self.assertEqual(self.run_signals()["S010"]["decision"], "Skip: duplicate")

    def test_known_contact_is_noted(self):
        self.assertIn("C007", self.run_signals()["S002"]["note"])

    def test_do_not_contact_domain_is_skipped(self):
        ctx = dict(self.ctx, sup_domain={"alderlogistics.example": "competitor"})
        rows = signals.evaluate(self.data["signals"], self.data, self.rules, ctx, self.messaging, self.templates, AS_OF)
        self.assertEqual({r["signal_id"]: r for r in rows}["S001"]["decision"], "Skip: do-not-contact")

    def test_matching_uses_domain_then_name(self):
        accts = self.data["accounts"]
        self.assertEqual(signals.match_account({"domain": "www.alderlogistics.example", "company": "x"}, accts, 0.8)[1], "domain")
        self.assertEqual(signals.match_account({"domain": "", "company": "Alder Logistics"}, accts, 0.8)[1], "name")
        self.assertIsNone(signals.match_account({"domain": "", "company": "Zzz Corp"}, accts, 0.8)[0])

    def test_sample_notes_pass_the_pre_send_checks(self):
        for r in self.run_signals().values():
            if r["draft"]:
                self.assertEqual([f for f in checks.check_touch(r["draft"], self.rules, self.messaging) if f[0] == "fail"], [], r["signal_id"])

    def test_notes_that_sound_like_watching_fail(self):
        t = dict(self.run_signals()["S001"]["draft"], body="Hi Avery, I see you follow our company. Want to learn more?")
        self.assertTrue(any("watched" in m for sev, m in checks.check_touch(t, self.rules, self.messaging)))

    def test_no_signal_file_means_no_lane_c(self):
        with tempfile.TemporaryDirectory() as tmp:
            for f in os.listdir(DATA):
                if f != "signals.csv":
                    shutil_copy(os.path.join(DATA, f), os.path.join(tmp, f))
            res = cli.run(tmp, os.path.join(tmp, "out"), AS_OF)
            self.assertEqual(res["signals"], [])

    def test_bad_signal_type_stops_the_run(self):
        rows = [dict(self.data["signals"][0], signal_type="scraped_everyone")]
        self.assertIn("signal_type", " ".join(signals.check_input(rows, self.rules)))


class Pipeline(unittest.TestCase):
    def test_full_run_writes_everything_and_sample_drafts_are_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = cli.run(DATA, tmp, AS_OF)
            for f in ("reach-plan.md", "nurture-tracks.md", "nurture-emails.md", "exports/nurture-email-copy.csv", "packs/A002.md", "exports/sequence-import.csv", "exports/direct-mail-list.csv", "exports/contact-lookups.csv",
                      "exports/enrichment-requests.csv", "exports/salesnav-account-list.csv", "exports/nurture-assignments.csv", "exports/sdr-queue.csv", "exports/tracking-sheet.csv", "exports/dispositions.csv", "exports/signal-outreach.csv"):
                self.assertTrue(os.path.exists(os.path.join(tmp, f)), f)
            self.assertEqual([f for f in res["findings"] if f["severity"] == "fail"], [])
            self.assertEqual(len(read(os.path.join(tmp, "exports", "sdr-queue.csv")).strip().splitlines()), 6)

    def test_mailing_list_has_only_ready_us_addresses_with_tracking(self):
        with tempfile.TemporaryDirectory() as tmp:
            cli.run(DATA, tmp, AS_OF)
            rows = read(os.path.join(tmp, "exports", "direct-mail-list.csv")).strip().splitlines()[1:]
            self.assertTrue(rows)
            self.assertTrue(all("dm-" in r and "utm_content=" in r for r in rows))
            self.assertNotIn("Jamie Cross", "\n".join(rows))  # no address

    def test_same_input_same_output(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            cli.run(DATA, a, AS_OF)
            cli.run(DATA, b, AS_OF)
            self.assertEqual(read(os.path.join(a, "reach-plan.md")), read(os.path.join(b, "reach-plan.md")))

    def test_column_map_reads_other_export_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = read(os.path.join(DATA, "contacts.csv"))
            with open(os.path.join(tmp, "c.csv"), "w", encoding="utf-8") as fh:
                fh.write(src.replace("first_name", "First Name", 1).replace("title", "Job Title", 1))
            rows = D.read_csv(os.path.join(tmp, "c.csv"), {"first_name": "First Name", "title": "Job Title"})
            self.assertIn("first_name", rows[0])
            self.assertIn("title", rows[0])

    def test_bad_input_stops_the_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "accounts.csv"), "w") as fh:
                fh.write("account_id,company\nA1,Acme\n")
            with self.assertRaises(SystemExit):
                cli.run(tmp, os.path.join(tmp, "out"), AS_OF, messaging_path=os.path.join(DATA, "messaging.json"))

    def test_check_catches_bad_tier_and_unknown_account(self):
        d = D.load(DATA)
        d["accounts"][0]["tier"] = "9"
        d["contacts"].append(dict(d["contacts"][0], account_id="ZZZ"))
        text = " ".join(D.check(d))
        self.assertIn("tier must be", text)
        self.assertIn("ZZZ", text)


class Hygiene(unittest.TestCase):
    def test_no_private_names(self):
        banned = [w[::-1] for w in ("nolispe", "tramlaw", "citambup", "ratsuen")] + ["rachel", "@gmail"]
        for base, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "output")]
            for n in files:
                if n.endswith((".pyc", ".DS_Store")) or n in ("LICENSE", "test_reachagent.py"):
                    continue
                with open(os.path.join(base, n), encoding="utf-8", errors="ignore") as fh:
                    text = fh.read().lower()
                for w in banned:
                    if w == "rachel" and n == "README.md":
                        continue
                    self.assertNotIn(w, text, f"{w!r} found in {n}")

    def test_sample_data_uses_reserved_example_domains(self):
        for name in ("contacts", "leads", "accounts"):
            for r in D.read_csv(os.path.join(DATA, name + ".csv")):
                for k in ("email", "domain"):
                    if r.get(k):
                        self.assertTrue(r[k].lower().rstrip().endswith(".example"), r[k])


if __name__ == "__main__":
    unittest.main()
