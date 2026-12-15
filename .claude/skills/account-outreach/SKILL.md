---
name: account-outreach
description: Follow-up after a B2B campaign launches. Triages campaign leads into SDR queue, nurture, hold or suppress; cleans a ZoomInfo or Clay contact export; maps the buying committee by title and finds role, contact-data, quality and engagement gaps; matches LinkedIn interest signals (followers, post reactions, comments, profile views) to the target account list and drafts a low-pressure note for each match; writes Sales Navigator search recipes and lookup specs for missing roles; drafts the copy for multi-channel SDR sequences (email, LinkedIn, phone, direct mail) from approved messaging and plans nurture tracks and drafts each nurture email (subject, body, call to action, timing); runs pre-send checks and writes import files. Use when someone asks who an SDR should contact, how to use people who follow or engage with the company on LinkedIn, how to nurture MQLs that are not sales-ready, how to build outreach for target accounts, or how to turn a ZoomInfo or Clay list into sequences.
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

## LinkedIn interest signals (Lane C)
If the user has people who followed the company, reacted to or commented on a post, or viewed a profile:
1. **Never read or scrape LinkedIn.** LinkedIn does not give out a page's follower list, and scraping breaks its rules. Ask the user to supply `signals.csv` from what LinkedIn shows them (admin notifications, post reactions and comments, "who viewed your profile", a Sales Navigator list if their version has one). Columns: signal_id, first_name, last_name, title, company, domain, signal_type (follows_company, reacted_to_post, commented_on_post, viewed_my_profile), signal_date, linkedin_url.
2. Lead form fills are real responses. They go in `leads.csv`, not `signals.csv`.
3. Run the tool. It matches by domain, then company name. Show the user every "Confirm the account first" row and ask a person to check the profile. Never guess a match.
4. Explain the score using the reason on each row. The points are the team's choices in `rules/rules.json`. A follow is the weakest signal. A signal over 90 days old is never used to open.
5. Rewrite the Reach out notes in the user's voice. Thank the person and offer something useful. Never write "I see you follow us" or "I noticed you viewed": it reads as being watched, and the pre-send check fails it.
6. Nothing is sent. The SDR edits and sends.

## Rules
- Plain, direct language. Short sentences.
- Never name the user's employer or any real company or person in outputs. The sample data is made up. Say so when showing sample output.
- Fit alone never routes to the SDR. Do not override that without the user's decision.
- Do not scrape LinkedIn or any site, and do not suggest tools that do.
