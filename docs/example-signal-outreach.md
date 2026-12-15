Made-up sample output from `sample-data/signals.csv`. Every person, company and link is invented.

# Example: LinkedIn interest signals (Lane C)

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
