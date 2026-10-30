def score(candidate: dict) -> float:
                                    
    signals = candidate.get("redrob_signals", {}) or {}
    days = signals.get("notice_period_days")

    if days is None:
        return 0.5                                 

    days = int(days)
    if days <= 30:
        return 1.0
    elif days <= 60:
        return 0.7
    elif days <= 90:
        return 0.4
    else:
        return 0.2
