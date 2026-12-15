# Account outreach and nurture plan

As of 2026-12-12. Drafts and lists only. A person approves everything before it is sent. Change the rules in `rules/` and run it again.

## Lane A: campaign leads

| Decision | Leads |
|---|---|
| SDR | 5 |
| Nurture | 7 |
| Hold: owned in CRM | 1 |
| Suppress | 5 |

Only a real response routes a lead to an SDR, and only when fit is A or B. Fit alone never routes.

### Send to the SDR queue

| Lead | Company | Priority | Respond within | Why |
|---|---|---|---|---|
| Uma Reed | Brightmoor Insurance | High | 4 hours | Real response (Form Submitted) and fit A |
| Cy Dow | Harbor Point Capital | High | 4 hours | Real response (Attended) and fit A |
| Hal Jun | Berlin Bank | High | 4 hours | Real response (Meeting booked) and fit B |
| Jo Lam | Pinecrest Logistics | High | 4 hours | Real response (Survey Completed) and fit A |
| Nick Po | Orchard Finance | Normal | 24 hours | Real response (Registered) and fit B |

### Hold: tell the owner

- Gil Ito (Tidewater Logistics): Already open_opp with Lee Account. Tell the owner, do not start a new sequence

### Suppress

- Di Fry (Ridgeway Bank): Suppressed company: existing customer
- Ed Gil (Rival Soft): Suppressed company: competitor
- Flo Han (Example Co): Do-not-contact list: do not contact
- Max Oh (Old Mail): Status is Hard bounced: do not send
- Nia Pak (Quit Co): Status is Unsubscribe: do not send

### Nurture

| Lead | Track | First send | Notes |
|---|---|---|---|
| Ana Lee | learn-champion | 2026-12-12 |  |
| Gus Rho | learn-champion | 2026-12-12 | Target account Cobalt Ridge Bank (tier 1): add to the outreach list |
| Ivy Tan | learn-champion | 2026-12-12 |  |
| Bo Kim | compare-end_user | 2026-12-12 |  |
| Ira Kay | learn-champion | 2026-12-12 | Confirm whether 'Clicked Link' should count as a response in your campaign member statuses |
| Kai Mo | learn-champion | 2026-12-19 (held) | Frequency cap reached (6 marketing emails in 30 days, cap 4): hold sends |
| Lia Ng | learn-champion | 2026-12-12 | Target account Eastlake Mutual (tier 2): add to the outreach list |

## Lane B: target accounts

| Account | Tier | Committee coverage | Contacts to use | Touches ready | Touches skipped | Gaps |
|---|---|---|---|---|---|---|
| Alder Logistics Group | 1 | 100% | 3 | 14 | 10 | 5 |
| Brightmoor Insurance | 1 | 67% | 2 | 16 | 0 | 1 |
| Cobalt Ridge Bank | 1 | 33% | 1 | 8 | 0 | 4 |
| Harbor Point Capital | 1 | 67% | 2 | 16 | 0 | 3 |
| Dunmore Health Network | 2 | 100% | 3 | 14 | 7 | 4 |
| Eastlake Mutual | 2 | 100% | 3 | 21 | 0 | 1 |
| Foxhall Credit Union | 2 | 50% | 1 | 5 | 2 | 2 |
| Garnet Freight | 3 | 100% | 1 | 4 | 0 | 0 |
| Ivywood Software | 3 | 100% | 1 | 4 | 0 | 0 |

### Gaps and what to do

**Alder Logistics Group** (Tier 1, owner Dana Owner)

- *Contact-data gaps (cannot reach them)*
  - Jamie Cross: phone blocked (no phone number)
  - Jamie Cross: mail blocked (incomplete mailing address)
  - Pat Ellis: email blocked (generic address)
  - Sam Ortiz: email blocked (email status is invalid)
- *Quality gaps (do not use yet)*
  - Sam Ortiz: email marked invalid

**Brightmoor Insurance** (Tier 1, owner Dana Owner)

- *Role gaps (who is missing)*
  - No usable technical evaluator (checks it works): no contact

```text
Search for the technical evaluator (checks it works) at Brightmoor Insurance
  Current company: Brightmoor Insurance (brightmoor.example)
  Title (keywords): "CRM Administrator" OR "Data Engineer" OR "Salesforce Administrator" OR "Systems Architect"
  Seniority level: Senior, Manager, Entry
  Function: Information Technology, Engineering
  Exclude title keywords: "intern" OR "former"
  Save the right person to the lead list: Reach: Brightmoor Insurance
  Check: the person's current employer and title on their profile, then add them to the contact export with the role.
  Filter names and Boolean support vary by Sales Navigator version. Adjust to what your screen offers.
```

**Cobalt Ridge Bank** (Tier 1, owner Lee Account)

- *Role gaps (who is missing)*
  - No usable economic buyer (signs the budget): a contact exists but is not usable (data last verified 2025-03-02 (650 days ago): re-verify before use)
  - No usable technical evaluator (checks it works): no contact
- *Quality gaps (do not use yet)*
  - Morgan Blake: data last verified 2025-03-02 (650 days ago): re-verify before use
  - Skyler Finch: duplicate of C006

```text
Search for the economic buyer (signs the budget) at Cobalt Ridge Bank
  Current company: Cobalt Ridge Bank (cobaltridge.example)
  Title (keywords): "Chief Data Officer" OR "Chief Information Officer" OR "Chief Operating Officer" OR "VP Customer Experience" OR "VP Marketing" OR "VP Operations"
  Seniority level: CXO, VP
  Function: Operations, Information Technology, Marketing
  Exclude title keywords: "assistant" OR "intern" OR "former"
  Save the right person to the lead list: Reach: Cobalt Ridge Bank
  Check: the person's current employer and title on their profile, then add them to the contact export with the role.
  Filter names and Boolean support vary by Sales Navigator version. Adjust to what your screen offers.
```

```text
Search for the technical evaluator (checks it works) at Cobalt Ridge Bank
  Current company: Cobalt Ridge Bank (cobaltridge.example)
  Title (keywords): "CRM Administrator" OR "Data Engineer" OR "Salesforce Administrator" OR "Systems Architect"
  Seniority level: Senior, Manager, Entry
  Function: Information Technology, Engineering
  Exclude title keywords: "intern" OR "former"
  Save the right person to the lead list: Reach: Cobalt Ridge Bank
  Check: the person's current employer and title on their profile, then add them to the contact export with the role.
  Filter names and Boolean support vary by Sales Navigator version. Adjust to what your screen offers.
```

**Harbor Point Capital** (Tier 1, owner Lee Account)

- *Role gaps (who is missing)*
  - No usable champion (wants it and pushes for it): a contact exists but is not usable (already working in the CRM with Pat Rep)
- *Quality gaps (do not use yet)*
  - Casey Lin: already working in the CRM with Pat Rep
- *Engagement gaps (known but silent)*
  - Drew Park (technical evaluator) has not engaged while others at the account have: give them their own touch

```text
Search for the champion (wants it and pushes for it) at Harbor Point Capital
  Current company: Harbor Point Capital (harborpoint.example)
  Title (keywords): "Director of Marketing Operations" OR "Head of Customer Data" OR "Director of Revenue Operations" OR "Marketing Operations Manager"
  Seniority level: Director, Manager
  Function: Marketing, Operations
  Exclude title keywords: "assistant" OR "intern" OR "former"
  Save the right person to the lead list: Reach: Harbor Point Capital
  Check: the person's current employer and title on their profile, then add them to the contact export with the role.
  Filter names and Boolean support vary by Sales Navigator version. Adjust to what your screen offers.
```

**Dunmore Health Network** (Tier 2, owner Sam Rep)

- *Contact-data gaps (cannot reach them)*
  - Lee Fox: email blocked (email status is unknown)
  - Lee Fox: linkedin blocked (no LinkedIn URL)
  - Lee Fox: phone blocked (no phone number)
- *Quality gaps (do not use yet)*
  - Robin Cole: title matches more than one role (economic_buyer, technical_evaluator): confirm the role

**Eastlake Mutual** (Tier 2, owner Sam Rep)

- *Quality gaps (do not use yet)*
  - Hal Winter: do-not-contact: asked not to be contacted

**Foxhall Credit Union** (Tier 2, owner Sam Rep)

- *Role gaps (who is missing)*
  - No usable economic buyer (signs the budget): no contact
- *Contact-data gaps (cannot reach them)*
  - Reese Grove: linkedin blocked (no LinkedIn URL)

```text
Search for the economic buyer (signs the budget) at Foxhall Credit Union
  Current company: Foxhall Credit Union (foxhallcu.example)
  Title (keywords): "Chief Data Officer" OR "Chief Information Officer" OR "Chief Operating Officer" OR "VP Customer Experience" OR "VP Marketing" OR "VP Operations"
  Seniority level: CXO, VP
  Function: Operations, Information Technology, Marketing
  Exclude title keywords: "assistant" OR "intern" OR "former"
  Save the right person to the lead list: Reach: Foxhall Credit Union
  Check: the person's current employer and title on their profile, then add them to the contact export with the role.
  Filter names and Boolean support vary by Sales Navigator version. Adjust to what your screen offers.
```


## Lane C: LinkedIn interest signals

People who followed the company, reacted to or commented on a post, or viewed a profile, matched to your target accounts. The list comes from LinkedIn's own screens, exported or copied by a person. Nothing here reads or scrapes LinkedIn.

| Decision | People |
|---|---|
| Confirm the account first | 1 |
| No action | 1 |
| Not a target account | 1 |
| Reach out | 3 |
| Skip: duplicate | 1 |
| Watch | 3 |

### Reach out

**Avery Quinn**, Chief Data Officer, Alder Logistics Group (Tier 1, owner Dana Owner). Score 10.

Why: Tier 1 account (3), economic buyer (3), commented on post (3), within 30 days (1).

```text
Hi Avery, thanks for adding to the conversation on our recent post. Clean, matched customer records mean fewer returned mailings and fewer manual fixes. If the cost and risk of customer data that cannot be trusted is on your list, I can send the duplicate-records checklist (fernhill.example/checklist) or answer a question. Dana Owner
```

**Morgan Blake**, Chief Information Officer, Cobalt Ridge Bank (Tier 1, owner Lee Account). Score 8.

Why: Tier 1 account (3), economic buyer (3), follows company (1), within 30 days (1).

Note: Already in the account contact list (C007). Use the signal as a reason to go first.

```text
Hi Morgan, thanks for following Fernhill Software. Teams in Financial services often tell us the cost and risk of customer data that cannot be trusted is the hard part. I can send the duplicate-records checklist (fernhill.example/checklist) if it would help. No reply needed if not. Lee Account
```

**Sasha Reeve**, VP Marketing, Dunmore Health Network (Tier 2, owner Sam Rep). Score 8.

Why: Tier 2 account (2), economic buyer (3), reacted to post (2), within 30 days (1).

```text
Hi Sasha, thanks for engaging with our recent post. Clean, matched customer records mean fewer returned mailings and fewer manual fixes. I can send the duplicate-records checklist (fernhill.example/checklist) if it would help. Sam Rep
```

### Confirm the account first

- Robin Tate (Cobalt Ridge Bancorp): 'Cobalt Ridge Bancorp' looks like Cobalt Ridge Bank but the name is not exact. Check the profile, then add the right domain to signals.csv. Tier 1 account (3), economic buyer (3), commented on post (3), within 30 days (1)

### Watch

- Lee Marsh (Alder Logistics Group): Tier 1 account (3), technical evaluator (2), reacted to post (2), 133 days ago (0). Older than 90 days, so too stale to open with. Look again if they do something new.
- Noel Park (Foxhall Credit Union): Tier 2 account (2), champion (2), follows company (1), within 30 days (1). Not enough yet. Add to a saved list and look again if they do something else.
- Cam Ortega (Garnet Freight): Tier 3 account (1), champion (2), follows company (1), 83 days ago (0). Not enough yet. Add to a saved list and look again if they do something else.

### No action

- Kit Ames (Ivywood Software): Tier 3 account (1), end user (0), follows company (1), within 30 days (1)

### Not a target account

- Pat Lowe (Ridgeway Bank): Ridgeway Bank is not in accounts.csv

### Skipped: duplicate

- Avery Quinn (Alder Logistics Group): Same person, company and signal already listed

## Pre-send checks

0 problems to fix and 3 warnings across 121 drafted touches.

- **WARN** Ivywood Software, Imogen Hart, email_intro: United Kingdom: confirm consent and lawful basis before sending
- **WARN** Ivywood Software, Imogen Hart, email_value: United Kingdom: confirm consent and lawful basis before sending
- **WARN** Ivywood Software, Imogen Hart, email_breakup: United Kingdom: confirm consent and lawful basis before sending

## Limits

- Title matching is a first guess. People review the role for each contact, especially the ones marked ambiguous.
- Data quality comes from your export. The tool flags stale and invalid data, it cannot check that an email is real. Verify in ZoomInfo or Clay.
- Platform limits and privacy rules change and vary by country. The checks are reminders, not legal advice.
- Drafts use fill-in templates. Edit them in your own voice before they go out.
