from keywords import PREFERRED_CITIES

_SALARY_BAND = (20.0, 80.0)                                            
_UNREALISTIC_MIN = 100.0                                             

def _location_score(candidate: dict) -> float:
    profile  = candidate.get("profile", {}) or {}
    signals  = candidate.get("redrob_signals", {}) or {}
    location = (profile.get("location") or "").lower()
    country  = (profile.get("country") or "").lower()
    relocate = bool(signals.get("willing_to_relocate", False))

    if any(city in location for city in PREFERRED_CITIES):
        return 1.0
    if "india" in country or "india" in location:
        return 0.7                                                 
    return 0.5 if relocate else 0.2

def _work_mode_score(candidate: dict) -> float:
    signals = candidate.get("redrob_signals", {}) or {}
    mode = (signals.get("preferred_work_mode") or "").lower()
    return {"hybrid": 1.0, "flexible": 1.0, "onsite": 0.8, "remote": 0.5}.get(mode, 0.6)

def _salary_score(candidate: dict) -> float:
    signals = candidate.get("redrob_signals", {}) or {}
    sal     = signals.get("expected_salary_range_inr_lpa") or {}
    s_min   = sal.get("min") or 0
    s_max   = sal.get("max") or 0

    if s_min == 0 and s_max == 0:
        return 0.7                            

    band_min, band_max = _SALARY_BAND
    overlaps = s_max >= band_min and s_min <= band_max
    if overlaps:
        return 1.0
    if s_min > _UNREALISTIC_MIN:
        return 0.5
    return 0.7

def score(candidate: dict) -> float:
                                    
    return float(min(1.0, (
        0.5 * _location_score(candidate)
        + 0.3 * _work_mode_score(candidate)
        + 0.2 * _salary_score(candidate)
    )))
