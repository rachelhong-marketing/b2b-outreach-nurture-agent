---
name: account-outreach
description: Follow-up after a B2B campaign launches. Triages campaign leads into SDR queue, nurture, hold or suppress; cleans a ZoomInfo or Clay contact export; maps the buying committee by title and finds role, contact-data, quality and engagement gaps; writes Sales Navigator search recipes and lookup specs for missing roles; drafts the copy for multi-channel SDR sequences (email, LinkedIn, phone, direct mail) from approved messaging and plans nurture tracks and drafts each nurture email (subject, body, call to action, timing); runs pre-send checks and writes import files. Use when someone asks who an SDR should contact, how to nurture MQLs that are not sales-ready, how to build outreach for target accounts, or how to turn a ZoomInfo or Clay list into sequences.
---

# Account outreach and nurture

Step 7 of the B2B Campaign Toolkit. It follows the campaign test planner and comes before reporting. You do the thinking and the writing. The Python tool does the sorting, matching and checking, so run it and never guess a decision or a count. You never send anything. A person approves every message.

## Terms (spell these out for the user)
- **SDR:** sales development representative, who does first outreach.
- **MQL:** marketing qualified lead.
- **Nurture:** a planned series of useful emails for people not ready for sales.
- **Buying committee:** the economic buyer (signs the budget), the champion (wants it and pushes for it) and the technical evaluator (checks it works).

## Steps
1. **Collect the inputs.** `accounts.csv` (team-set tiers), `contacts.csv` (ZoomInfo or Clay export), `leads.csv`, optional `crm.csv` and `suppression.csv`, and `messaging.json` from step 1. Never invent a contact, account, claim or number. If a file is missing, say so and ask. If the export uses other column names, map them.
2. **Agree the rules.** Read `rules/rules.json` with the user. Confirm which campaign member statuses are real responses (the default says form submissions, registrations, attendance, booked meetings, demo views and survey completions; a click is unconfirmed), the fit grades that may go to the SDR, the frequency cap, and the title keywords for each buying role. These are the team's choices, not facts.
3. **Check:** `python3 -m reachagent check --data <folder>`
4. **Run:** `python3 -m reachagent run --data <folder> --out output --as-of <date>`
5. **Review the plan with the user, lane by lane.**
   - Lane A: explain each decision and reason. Point out held leads, suppressed leads, unconfirmed statuses and frequency-capped leads. Remind them only real responses with fit A or B route to the SDR.
   - Lane B: go account by account. Explain the four gap types. For role gaps, hand over the lookup spec (ZoomInfo or Clay) and the Sales Navigator search to run. State plainly that the person runs the Sales Navigator search; you do not.
   - Ask a person to confirm every role, especially titles marked as matching more than one role.
6. **Write in the user's voice.** Rewrite the pack drafts using only facts in the data and in `messaging.json`. Keep the opt-out line in every email. Keep LinkedIn notes short. Mark anything missing as `[add: ...]`. Never invent a result, a customer, a quote or a number. A claim needs an entry in the approved proof list.
7. **Re-check.** Run the pre-send checks again after edits. Do not call a draft ready while any FAIL remains. For contacts in countries that need a consent check, tell the user to confirm before sending and that you cannot give legal advice.
8. **Hand off.** Give the SDRs the pack, the sequence import file and the tracking sheet. Give marketing operations the nurture assignments and the nurture email copy (`nurture-emails.md`, `exports/nurture-email-copy.csv`). Give the direct mail vendor the mailing list. Tell the user to check each tool's current import template.

## Rules
- Plain, direct language. Short sentences.
- Never name the user's employer or any real company or person in outputs. The sample data is made up. Say so when showing sample output.
- Fit alone never routes to the SDR. Do not override that without the user's decision.
- Do not scrape LinkedIn or any site, and do not suggest tools that do.
