_TIER_BONUS = {
    "tier_1": 0.03,
    "tier_2": 0.01,
    "tier_3": 0.00,
}

def score(candidate: dict) -> float:
                                                      
    edu = candidate.get("education", []) or []
    if not edu:
        return 0.00
    best = max(
        _TIER_BONUS.get(e.get("tier", "tier_3"), 0.00)
        for e in edu
    )
    return float(min(0.03, best))
