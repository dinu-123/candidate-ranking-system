def generate(candidate: dict, rank: int, scores: dict) -> str:
    

       
    profile  = candidate.get("profile", {}) or {}
    signals  = candidate.get("redrob_signals", {}) or {}
    career   = candidate.get("career_history", []) or []
    edu      = candidate.get("education", []) or []

    title   = profile.get("current_title") or "Unknown Title"
    company = profile.get("current_company") or "Unknown Company"
    yoe     = profile.get("years_of_experience") or 0
    loc     = profile.get("location") or "Unknown Location"

    f1 = scores.get("F1", 0)
    f2 = scores.get("F2", 0)
    f3 = scores.get("F3", 0)
    f5 = scores.get("F5", 0)
    f7 = scores.get("F7", 0)

                                                                                
    positives = []

    if f1 >= 0.65:
        positives.append("strong JD semantic alignment")

    if f2 >= 0.65:
        ai_roles = [
            r for r in career
            if any(kw in (r.get("title") or "").lower()
                   for kw in {"ml", "ai", "nlp", "search", "research", "data scientist"})
        ]
        if ai_roles:
            best_company = ai_roles[0].get("company", company)
            positives.append(f"production ML at {best_company}")
        else:
            positives.append("strong production ML track record")

    resp = float(signals.get("recruiter_response_rate") or 0)
    if signals.get("open_to_work_flag") and resp >= 0.7:
        positives.append(f"actively available ({int(resp * 100)}% response rate)")

    gh = signals.get("github_activity_score")
    if gh and float(gh) >= 70:
        positives.append(f"GitHub score {gh}")

    if f5 >= 0.6:
        positives.append("verified platform assessments")

                         
    top_edu = next((e for e in edu if (e.get("tier") or "") == "tier_1"), None)
    if top_edu:
        positives.append(f"{top_edu.get('degree', 'degree')} from {top_edu.get('institution', 'top institution')}")

                                                                               
    concerns = []
    notice = signals.get("notice_period_days") or 0
    if int(notice) > 60:
        concerns.append(f"{notice}-day notice period")
    if not signals.get("open_to_work_flag"):
        concerns.append("not actively seeking")
    if f3 < 0.3:
        concerns.append("low recent platform activity")

                                                                               
    pos_str = "; ".join(positives[:3]) if positives else "relevant ML background"
    s1 = (
        f"{title} at {company} ({yoe:.1f} yrs, {loc}) — "
        f"rank #{rank} driven by: {pos_str}."
    )

    if rank <= 10:
        s2 = "High-confidence top-10 pick for production AI/NLP fit."
    elif concerns:
        s2 = f"Consideration: {', '.join(concerns[:2])}."
    else:
        s2 = ""

    return (s1 + (" " + s2 if s2 else "")).strip()[:500]
