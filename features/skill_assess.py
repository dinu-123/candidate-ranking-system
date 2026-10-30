from keywords import JD_ASSESSMENT_KEYS

_DEFAULT = 0.2

def score(candidate: dict) -> float:
                                    
    signals     = candidate.get("redrob_signals", {}) or {}
    assessments = signals.get("skill_assessment_scores") or {}

    relevant = [
        float(v) / 100.0
        for k, v in assessments.items()
        if k.lower() in JD_ASSESSMENT_KEYS and v is not None
    ]

    if not relevant:
        return _DEFAULT

    return float(min(1.0, sum(relevant) / len(relevant)))
