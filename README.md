# B2B Account Outreach and Nurture Agent

> **B2B Campaign Toolkit**, step 7 of 10
>
> [1. Position](https://github.com/rachelhong-marketing/b2b-product-marketing-agent) → [2. Plan](https://github.com/rachelhong-marketing/b2b-campaign-assistant) → [3. Content](https://github.com/rachelhong-marketing/b2b-content-strategy-assistant) → [4. Audit](https://github.com/rachelhong-marketing/b2b-geo-audit-kit) → [5. Set up](https://github.com/rachelhong-marketing/b2b-paid-media-planner) → [6. Test](https://github.com/rachelhong-marketing/b2b-campaign-test-planner) → **7. Reach** → [8. Report](https://github.com/rachelhong-marketing/b2b-campaign-reporting-agent) → [9. Prove](https://github.com/rachelhong-marketing/b2b-pipeline-attribution-tool) → [10. Optimize](https://github.com/rachelhong-marketing/b2b-paid-media-optimizer)

After a campaign launches, three groups of people need follow-up. Campaign leads who responded but are not ready for sales need **nurture**. Target-account contacts pulled from a data provider (ZoomInfo, Clay) need **SDR outreach** (sales development reps). A third group is people who showed interest in your company on LinkedIn: new followers, people who reacted to or commented on a post, people who viewed a profile. This agent handles all three: it decides where each lead goes, finds the gaps in each target account's contacts, matches LinkedIn interest signals to your target accounts, and drafts the outreach for a person to approve. It works as a Claude skill or an agent, with a small Python tool that does the counting and checking. It never sends anything.

## What it writes, and what it doesn't

| | Written by the agent | Not written or done by the agent |
|---|---|---|
| SDR email | A full draft of each email: subject, body, opt-out line | Sending it |
| LinkedIn | Connection notes and follow-up messages | Posting or sending them |
| Phone | Call talking points | Making the call |
| Direct mail | The copy, plus a tracking code, short link and QR line | Printing or mailing it |
| Nurture emails | A full draft of each email in every track that has leads: subject, body, call to action, with merge tags for first name and unsubscribe link ([example](docs/example-nurture-emails.md)), plus the send timing | Sending them, or setting up the automation in your email platform |
| LinkedIn interest notes | A short, low-pressure note for each person who showed interest and works at a target account ([example](docs/example-signal-outreach.md)) | Reading LinkedIn, scraping follower lists or sending the note |
| Facts and claims | Only what is in your approved messaging file (step 1). Anything missing shows as `[add: ...]` | Inventing proof, numbers or customer names |

Nurture emails use only the assets and proof in your approved messaging file. Nurture sends are marketing email, so they carry an unsubscribe link and your postal address instead of the reply-to-opt-out line the SDR emails use. Every draft goes through the [pre-send checks](#pre-send-checks) and is meant to be edited into your own voice before a person sends it.

All data here is made up. Fernhill Software is a fictional company, the accounts and people are invented, and every email domain ends in `.example`. Python 3 only, no packages to install.

## The three lanes

| | Lane A: campaign leads | Lane B: target accounts |
|---|---|---|
| Who | People who touched a campaign: opened, clicked, registered, filled a form | Contacts at accounts your team chose, exported from ZoomInfo or Clay |
| Question | Nurture, SDR, hold or suppress? | Who do we have, who is missing, how do we reach them? |
| Output | A decision and reason for every lead, nurture track and schedule, an SDR queue | Contact gaps with the action to fix each one, an outreach pack for each account, import files |

Lane C is described [below](#lane-c-linkedin-interest-signals). Lanes A and B use the same rule: **only a real response routes a lead to an SDR, and only when fit is A or B.** Fit alone never routes. People who were added to a campaign, were sent an email or opened one go to nurture. This prevents the SDR queue from filling with people who never responded.

## What you give it

| File | What it is |
|---|---|
| `accounts.csv` | Your target accounts with a tier of 1, 2 or 3 (set by your team) and an owner |
| `contacts.csv` | The ZoomInfo or Clay export: name, title, email, email status, phone, LinkedIn URL, mailing address, country, last verified date. Add an `engaged` column if you know who responded |
| `leads.csv` | Campaign leads with the campaign, campaign member status, fit grade (A, B or C) and marketing emails in the last 30 days |
| `signals.csv` (optional) | People who showed interest on LinkedIn: name, title, company, domain if you have it, the signal type and date. A person exports or copies this from LinkedIn's own screens. See [Lane C](#lane-c-linkedin-interest-signals) |
| `crm.csv` (optional) | Emails already in the CRM, with status and owner |
| `suppression.csv` (optional) | Customers, competitors and do-not-contact people, by domain or email |
| `messaging.json` | The approved messaging, proof claims and assets from step 1. Drafts may only use these |
| `rules/` | Your rules: which statuses are real responses, title keywords for each buying role, the frequency cap, sequences and templates |

Your export's column names will differ. Pass a column map (`colmaps` in `cli.run`, or rename the headers) so your file reads in. The sample columns are modeled on what a typical export contains, not on a specific vendor's exact headers.

## What you get

| Output | What it is | Example |
|---|---|---|
| Plan | Lead decisions, the SDR queue, nurture list, account gaps with actions, pre-send checks | [Plan](docs/example-plan.md) |
| Outreach pack | For each account, every touch for every contact, by day and channel, with skipped touches and the reason | [Pack](docs/example-outreach-pack.md) |
| Nurture tracks | Learn, compare and decide tracks with spacing, exit and restart rules | [Tracks](docs/nurture-tracks.md) |
| Nurture email copy | The drafted emails for each track in use, as a readable file and as a CSV to load into your email platform | [Emails](docs/example-nurture-emails.md), `exports/nurture-email-copy.csv` |
| LinkedIn signal matches | Each person marked reach out, confirm the account, watch or no action, with the score, the reason and a drafted note | [Signals](docs/example-signal-outreach.md), `exports/signal-outreach.csv` |
| Lookup and enrichment files | One row per missing role (for a ZoomInfo or Clay lookup) and one per missing contact detail | [Enrichment](docs/example-enrichment-requests.csv) |
| Exports | Sequence import file, direct mail list with tracking codes, Sales Navigator account list, SDR queue, tracking sheet, outcome codes | `output/exports/` |

## Lane C: LinkedIn interest signals

Someone who follows your company, reacts to a post or looks at a profile is at least a little interested. If they also work at one of your target accounts, that is a good reason for an SDR to say hello. Lane C finds those people and drafts the note.

**Where the list comes from.** LinkedIn does not give anyone the full list of a company page's followers. A page admin sees totals and breakdowns, not names, and tools that scrape the list break LinkedIn's rules and can get an account banned. This agent does not do that. Instead, a person collects the signals LinkedIn does show them and puts them in `signals.csv`:

- **New followers or post reactions:** the page admin's notifications and the post's reactions list.
- **Comments:** the comment thread on a post.
- **Profile viewers:** the SDR's own "who viewed your profile" screen.
- **Sales Navigator:** if your version has a filter for people who follow your company, use it and save the list. Filters change by version, so check yours.
- **Lead form fills are different.** Someone who fills in a LinkedIn lead form made a real response. Put them in `leads.csv`, and Lane A will route them.

**What the agent does with the list.**

1. Matches each person's company to `accounts.csv`, first by domain, then by company name. A name that is close but not exact (for example "Bancorp" and "Bank") is flagged for a person to confirm. It is never guessed.
2. Skips anyone at a do-not-contact domain, and anyone listed twice.
3. Scores each person: the account's tier, their buying role (from the title), how strong the signal is (a comment counts more than a follow), and how recent it is. The points are in `rules/rules.json`, under `signals`. They are the team's choices, so change them.
4. Sorts each person into **Reach out**, **Confirm the account first**, **Watch** or **No action**. A signal older than 90 days is never used to open a conversation.
5. Drafts a short note for each Reach out person, in the account owner's name, using only your approved messaging. If the person is already in the account's contact list, it says so, so the SDR uses the signal as the reason to go first.

**How the note is written.** It thanks the person and offers something useful, for example "thanks for following us, I can send a short checklist". It never says "I see you follow us" or "I noticed you viewed". That reads as being watched, and it lowers replies. The pre-send checks fail any note that does.

| Signal | What the note says |
|---|---|
| Follows the company | Thanks for following. Teams like yours say X is the hard part. I can send a checklist |
| Reacted to a post | Thanks for engaging with the post. One line of value. I can send a checklist |
| Commented on a post | Thanks for adding to the conversation. One line of value. A checklist or an answer to a question |
| Viewed a profile | Thanks for stopping by. What I work on. I can send a checklist |

A signal is a reason to say hello, not a buying signal. A follow is the weakest one. The agent does not send the note. An SDR reads it, edits it and sends it.

## What "gaps" means

| Type | Meaning | What the agent does |
|---|---|---|
| Role gap | A buying role has no usable contact (for example, no technical evaluator) | A lookup spec for ZoomInfo or Clay and a Sales Navigator search for you to run |
| Contact-data gap | You have the person but cannot reach them on a channel: no email, generic address, no phone, no LinkedIn URL, incomplete mailing address | An enrichment request, and the touches that need it are skipped with the reason |
| Quality gap | The record should not be used yet: duplicate, stale (last verified over a year ago), invalid email, already in the CRM with an owner, do-not-contact, a title that fits more than one role | Held out of sequences, with the reason |
| Engagement gap | The person is known but silent while others at the account responded | Flagged so they get their own touch |

### The Sales Navigator step

When a target account is missing a key role, the agent writes a search for you to run in LinkedIn Sales Navigator: company, job title keywords, seniority, function, titles to leave out, and a name for the saved list. It does not log in to or scrape LinkedIn. You run the search, pick the right people, and save them. It can also export your accounts as a CSV to upload as an account list. Filter names and Boolean (OR / AND) support vary by Sales Navigator version, so adjust to what your screen shows. To find and verify a contact's email or phone number, use ZoomInfo or Clay.

For example, for an account with no data governance contact:

- Company: Acme Corp
- Title keywords: "data governance" OR "data quality" OR "data steward"
- Seniority: Director, VP
- Function: Information Technology
- Exclude titles: intern, student, consultant
- Save to list: Acme - Data Governance

## Sequences and nurture

- **SDR sequences:** Tier 1 has 8 touches over 21 days across email, LinkedIn, phone and direct mail. Tier 2 has 7 over 23 days without direct mail. Tier 3 has 4 light touches. Edit `rules/sequences.json`.
- **Sender:** the account owner in `accounts.csv`.
- **Direct mail:** each piece gets a tracking code, a short link with UTM parameters and a QR line, so replies tie back to the mail. Only complete US addresses are included.
- **Nurture:** learn, compare and decide tracks by persona, with a drafted email for each step (see `rules/templates.json`, under `nurture`). Stage comes from the campaign member status. A lead who reached the cap of marketing emails in 30 days is held. Emails are spaced at least 7 days apart. A lead leaves for the SDR queue on a real response and fit A or B, or is removed on unsubscribe, bounce or do-not-contact.

## Pre-send checks

Every drafted touch is checked for: unfilled placeholders, notes that sound like you watched the person (LinkedIn signal notes), risky phrases, numbers that are not in the approved claims, email subject and length, an opt-out line in every SDR email (an unsubscribe link and postal address in every nurture email), LinkedIn note and message length, a tracking link on direct mail, and a warning for contacts in countries that need a consent check. The limits are in `rules/rules.json` and platforms change them, so confirm yours.

## Try it

```
python3 -m reachagent check --data sample-data
python3 -m reachagent run --data sample-data --out output --as-of 2026-12-12
python3 -m unittest discover -s tests
```

## Feeds the next steps

`tracking-sheet.csv` and `dispositions.csv` give the SDRs one place to log replies, meetings and outcome codes. Step 8 (Report) and step 9 (Prove) join to them, using the same account and contact IDs.

## What this does not do

- It does not send email, post to LinkedIn, mail anything or call anyone.
- It does not read LinkedIn, scrape follower lists or log in to any account. A person supplies `signals.csv` from what LinkedIn shows them.
- A LinkedIn interest signal is not a purchase signal. The score only helps an SDR choose who to say hello to first.
- It does not check that an email address is real. Verify in ZoomInfo or Clay.
- Title matching is a first guess. A person confirms the role for each contact, especially the ones marked as matching more than one role.
- Privacy rules vary by country and change. The checks are reminders, not legal advice.
- The drafts, both SDR outreach and nurture emails, are fill-in templates. Edit them into your own voice before they go out.
- It does not build the nurture program in your email platform. You load the copy and set the send schedule from the track.

## The Claude skill

`.claude/skills/account-outreach/SKILL.md` tells Claude how to run the agent, match LinkedIn interest signals to target accounts, review the plan with you, rewrite the drafts in your voice using only approved facts, and hand the files to the SDRs.

## Files

```
reachagent/                triage, contacts, signals, recipes, sequences, nurture, checks, exports, report, cli
rules/                     rules.json, sequences.json, templates.json
sample-data/               made-up accounts, contacts, leads, LinkedIn signals, CRM, suppression list, messaging
tests/test_reachagent.py   61 tests, including a check for private names
.claude/skills/            the Claude skill
docs/                      example plan, outreach pack, nurture tracks, LinkedIn signal notes, enrichment file
```

## The B2B Campaign Toolkit

Ten tools, one per step of a B2B campaign, from positioning to optimizing live spend. Each works on its own; together they cover the whole cycle. All sample data is made up.

| Step | Tool | What it does |
|---|---|---|
| 1. Position | [B2B Product Marketing Agent](https://github.com/rachelhong-marketing/b2b-product-marketing-agent) | Assist the product marketer: draft ideal customer profile hypotheses from deals, target accounts and sales notes, read competitors' public websites for competitive intelligence, and suggest positioning and messaging moves, plus persona guides, pitch deck outlines and messaging pillars backed by approved proof. The product marketer decides. |
| 2. Plan | [B2B Campaign Assistant](https://github.com/rachelhong-marketing/b2b-campaign-assistant) | Turn the positioning into a campaign angle, write the campaign plan and core brief, then draft execution briefs, keywords, landing page and ad copy, all checked before launch. |
| 3. Content | [B2B Content Strategy Assistant](https://github.com/rachelhong-marketing/b2b-content-strategy-assistant) | Pick content topics inside the campaign angle from audience questions, news, competitors and keyword data, outline and check each piece so search and AI answer tools can quote it, and log whether AI answers cite you. |
| 4. Audit | [B2B GEO Audit Kit](https://github.com/rachelhong-marketing/b2b-geo-audit-kit) | Check that your pages can be found and quoted by search and AI answer tools, and audit the content strategy for coverage gaps, stale and competing pages and funnel balance. |
| 5. Set up | [B2B Paid Media Planner](https://github.com/rachelhong-marketing/b2b-paid-media-planner) | Forecast budget by channel from past results, plan channels and retargeting, then build and check tracking links before launch. |
| 6. Test | [B2B Campaign Test Planner](https://github.com/rachelhong-marketing/b2b-campaign-test-planner) | Plan tests in waves, let the ad platform call the winner, check MQLs, and size tests when volume is small. |
| 7. Reach | **B2B Account Outreach and Nurture Agent** (this repo) | After launch, route leads to nurture or the SDR, find the gaps in target-account contacts from ZoomInfo or Clay, match LinkedIn followers and post engagers to your target accounts, and draft sequences, nurture emails and soft first notes for a person to approve. |
| 8. Report | [B2B Campaign Reporting Agent](https://github.com/rachelhong-marketing/b2b-campaign-reporting-agent) | Consolidate ad platform and CRM data into one file, check every channel and funnel stage for gaps, and draft insights. |
| 9. Prove | [B2B Pipeline Attribution Tool](https://github.com/rachelhong-marketing/b2b-pipeline-attribution-tool) | Check the CRM data can be trusted, then show sourced and influenced pipeline. |
| 10. Optimize | [B2B Paid Media Optimizer](https://github.com/rachelhong-marketing/b2b-paid-media-optimizer) | Read ad results, find waste, wearing-out creatives and awareness problems, and recommend a capped budget move and the next tests. |

### Which tool is for your role

| If you are a... | Start with |
|---|---|
| Product marketer | [1. Product Marketing Agent](https://github.com/rachelhong-marketing/b2b-product-marketing-agent) |
| Demand gen or campaign manager | [2. Campaign Assistant](https://github.com/rachelhong-marketing/b2b-campaign-assistant), [5. Paid Media Planner](https://github.com/rachelhong-marketing/b2b-paid-media-planner), [6. Campaign Test Planner](https://github.com/rachelhong-marketing/b2b-campaign-test-planner), [7. Account Outreach and Nurture Agent](https://github.com/rachelhong-marketing/b2b-outreach-nurture-agent), [10. Paid Media Optimizer](https://github.com/rachelhong-marketing/b2b-paid-media-optimizer) |
| Content marketer or SEO owner | [3. Content Strategy Assistant](https://github.com/rachelhong-marketing/b2b-content-strategy-assistant), [4. GEO Audit Kit](https://github.com/rachelhong-marketing/b2b-geo-audit-kit) |
| Paid media manager | [5. Paid Media Planner](https://github.com/rachelhong-marketing/b2b-paid-media-planner), [6. Campaign Test Planner](https://github.com/rachelhong-marketing/b2b-campaign-test-planner), [10. Paid Media Optimizer](https://github.com/rachelhong-marketing/b2b-paid-media-optimizer) |
| SDR or ABM team | [7. Account Outreach and Nurture Agent](https://github.com/rachelhong-marketing/b2b-outreach-nurture-agent) |
| Marketing operations or analytics | [6. Campaign Test Planner](https://github.com/rachelhong-marketing/b2b-campaign-test-planner), [8. Campaign Reporting Agent](https://github.com/rachelhong-marketing/b2b-campaign-reporting-agent), [9. Pipeline Attribution Tool](https://github.com/rachelhong-marketing/b2b-pipeline-attribution-tool) |

## About the author

**Rachel Hong** has worked in B2B demand generation and marketing analytics for more than ten years, at marketing and advertising technology companies. She builds campaigns, reporting and the AI workflows that help marketing teams plan and measure them.

[LinkedIn](https://www.linkedin.com/in/rachelhongatbaruch/)

MIT license.
