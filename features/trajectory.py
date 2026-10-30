from keywords import AI_PROG_PATTERN, NLP_IR_PATTERN, LATERAL_PATTERN

def _text_density(text: str, pattern) -> float:
                                                                                       
    if not text:
        return 0.0
    matches = set(m.group(0).lower() for m in pattern.finditer(text))
                                                             
    return min(1.0, len(matches) / 3.0)

def _progression_depth(career: list) -> float:
    

       
    if len(career) < 2:
        return 0.5                                  

                                                                    
    newest = career[:2]
    oldest = career[-2:]

    def avg_density(roles):
        combined = " ".join(
            (r.get("title") or "") + " " + (r.get("description") or "")
            for r in roles
        )
        return _text_density(combined, AI_PROG_PATTERN)

    new_density = avg_density(newest)
    old_density = avg_density(oldest)
    delta = new_density - old_density              

                                                                       
    return float(min(1.0, max(0.0, 0.5 + delta * 0.5)))

def _hopping_score(career: list) -> float:
    

       
    past = [r for r in career if not r.get("is_current", False)]
    if not past:
        return 1.0                                   

    tenures = [r.get("duration_months") or 0 for r in past]
    avg = sum(tenures) / len(tenures)

    if avg >= 18:
        return 1.0
    elif avg <= 6:
        return 0.0
    else:
        return (avg - 6.0) / 12.0                           

def _nlp_ir_consistency(career: list) -> float:
    

       
    ml_role_texts = []
    for role in career:
        combined = (role.get("title") or "") + " " + (role.get("description") or "")
        if AI_PROG_PATTERN.search(combined):
            ml_role_texts.append(combined)

    if not ml_role_texts:
        return 0.3                                       

    nlp_count    = sum(1 for t in ml_role_texts if NLP_IR_PATTERN.search(t))
    lateral_count = sum(1 for t in ml_role_texts if LATERAL_PATTERN.search(t))
    total        = nlp_count + lateral_count

    if total == 0:
        return 0.5                                        

    return float(nlp_count / total)

def score(candidate: dict) -> float:
                                    
    career = candidate.get("career_history", []) or []

    if not career:
        return 0.3

    progression = _progression_depth(career)
    hopping     = _hopping_score(career)
    consistency = _nlp_ir_consistency(career)

    raw = 0.5 * progression + 0.35 * hopping + 0.15 * consistency
    return float(min(1.0, max(0.0, raw)))
