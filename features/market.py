import bisect

def _pct_rank(value: float, sorted_values: list) -> float:
                                                       
    if not sorted_values:
        return 0.5
    return bisect.bisect_right(sorted_values, value) / len(sorted_values)

def score(candidate: dict, stats: dict) -> float:
    

       
    signals = candidate.get("redrob_signals", {}) or {}

    saved      = float(signals.get("saved_by_recruiters_30d") or 0)
    views      = float(signals.get("profile_views_received_30d") or 0)
    endorsements = float(signals.get("endorsements_received") or 0)

    saved_pct   = _pct_rank(saved,        stats.get("saved_by_recruiters_30d_sorted", []))
    views_pct   = _pct_rank(views,         stats.get("profile_views_received_30d_sorted", []))
    endorse_pct = _pct_rank(endorsements,  stats.get("endorsements_received_sorted", []))

    return float(min(1.0, 0.5 * saved_pct + 0.3 * views_pct + 0.2 * endorse_pct))
