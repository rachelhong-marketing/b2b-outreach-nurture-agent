"""Turn a role gap into something a person can act on: a lookup spec for ZoomInfo or Clay, and a Sales Navigator search recipe."""


def lookup(account, role, rules):
    spec = rules["role_search"][role]
    return {
        "account_id": account["account_id"], "company": account["company"], "domain": account["domain"], "role": role,
        "title_keywords": " | ".join(spec["titles"]), "seniority": " | ".join(spec["seniority"]),
        "department": " | ".join(spec["functions"]), "exclude_titles": " | ".join(spec["exclude"]),
        "location": account.get("region", ""),
    }


def salesnav_text(account, role, rules, list_name=None):
    s = lookup(account, role, rules)
    titles = " OR ".join(f'"{t}"' for t in rules["role_search"][role]["titles"])
    ex = " OR ".join(f'"{t}"' for t in rules["role_search"][role]["exclude"])
    list_name = list_name or f"Reach: {account['company']}"
    return "\n".join([
        f"Search for the {rules['roles'][role]['label']} at {account['company']}",
        f"  Current company: {account['company']} ({account['domain']})",
        f"  Title (keywords): {titles}",
        f"  Seniority level: {s['seniority'].replace(' | ', ', ')}",
        f"  Function: {s['department'].replace(' | ', ', ')}",
        f"  Exclude title keywords: {ex}",
        f"  Save the right person to the lead list: {list_name}",
        "  Check: the person's current employer and title on their profile, then add them to the contact export with the role.",
        "  Filter names and Boolean support vary by Sales Navigator version. Adjust to what your screen offers.",
    ])
