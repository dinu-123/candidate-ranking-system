from keywords import (
    TITLE_RULES, AI_PROD_PATTERN, AI_KEYWORD_MAX_EXPECTED,
    IT_SERVICES_FIRMS,
)

def _title_score_single(title: str, description: str) -> float:
    

       
    t    = title.lower()
    desc = description.lower()

                                                                               
    is_junior = t.startswith("junior ") or " junior " in " " + t + " "

    for keywords, raw_score in TITLE_RULES:
        if any(kw in t for kw in keywords):
            if raw_score == 0.65:
                return 0.65 if AI_PROD_PATTERN.search(desc) else 0.35
            if raw_score == 1.0 and is_junior:
                                                                 
                return 0.65
            return raw_score

    return 0.30                                                                

def _best_title_score(career: list) -> float:
    

       
    if not career:
        return 0.0

    role_scores = [
        _title_score_single(
            r.get("title", "") or "",
            r.get("description", "") or "",
        )
        for r in career
    ]

    if len(role_scores) == 1:
        return role_scores[0]

    if len(role_scores) == 2:
        return min(1.0, 0.60 * role_scores[0] + 0.40 * role_scores[1])

                         
    return min(
        1.0,
        0.50 * role_scores[0]                                 
        + 0.30 * role_scores[1]                             
        + 0.20 * max(role_scores[2:]),                             
    )

def _ai_keyword_density(career: list) -> float:
    

       
    all_desc = " ".join(r.get("description", "") or "" for r in career)
    if not all_desc:
        return 0.0
    matched = len(set(m.group(0).lower() for m in AI_PROD_PATTERN.finditer(all_desc)))
    return min(1.0, matched / AI_KEYWORD_MAX_EXPECTED)

def _only_services_career(career: list) -> bool:
                                                                             
    if not career:
        return False
    for role in career:
        company = (role.get("company") or "").lower()
        if not any(firm in company for firm in IT_SERVICES_FIRMS):
            return False
    return True

def score(candidate: dict) -> float:
                                    
    career = candidate.get("career_history", []) or []

    best_title = _best_title_score(career)
    ai_density = _ai_keyword_density(career)
                                                           
                                                               
    services_component = 0.2 * (1.0 - (0.25 if _only_services_career(career) else 0.0))

    raw = 0.5 * best_title + 0.3 * ai_density + services_component
    return float(min(1.0, max(0.0, raw)))
