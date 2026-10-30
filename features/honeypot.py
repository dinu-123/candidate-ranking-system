from datetime import date, datetime
from keywords import COMPANY_FOUNDED, CURRENT_YEAR

TODAY = date.today()
ROLE_OVERLAP_TOLERANCE_MONTHS = 3                                                         

                                                                                
                                                                              
                                                                           
FICTIONAL_COMPANIES = {
    "wayne enterprises",                       
    "stark industries",                       
    "umbrella corporation",                
    "initech",                           
    "dunder mifflin",                  
    "acme",                              
    "globex",                            
    "cyberdyne systems",               
    "spacely sprockets",                
    "mom's friendly robot",          
}

                                                                                
                                                                            
                                                                           
                                                                            
                                                                            
                                                
JUNIOR_TITLE_SENIOR_YOE_THRESHOLD = 5.0          

def _parse_date(s: str | None) -> date | None:
                                                                        
    if not s:
        return None
    for fmt in ("%Y-%m-%d", "%Y-%m", "%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None

def detect_honeypot(candidate: dict) -> bool:
    

       
    profile  = candidate.get("profile", {}) or {}
    career   = candidate.get("career_history", []) or []
    edu      = candidate.get("education", []) or []
    skills   = candidate.get("skills", []) or []

    total_months = sum(r.get("duration_months") or 0 for r in career)
    stated_yoe   = float(profile.get("years_of_experience") or 0)

                                                                               
    grad_years = [
        int(e["end_year"]) for e in edu
        if isinstance(e.get("end_year"), (int, float)) and e["end_year"]
    ]
    if grad_years:
        earliest_grad = min(grad_years)
        max_possible_months = (CURRENT_YEAR - earliest_grad + 1) * 12
        if total_months > max_possible_months:
            return True

                                                                                
    if stated_yoe and total_months > (stated_yoe + 3) * 12:
        return True

                                                                                
    for role in career:
        s = _parse_date(role.get("start_date"))
        if s and s > TODAY:
            return True

                                                                               
    dated_roles = []
    for role in career:
        s = _parse_date(role.get("start_date"))
        e = _parse_date(role.get("end_date")) if role.get("end_date") else TODAY
        if s and e and s < e:
            dated_roles.append((s, e))
    dated_roles.sort()
    for i in range(len(dated_roles) - 1):
        _, end_a = dated_roles[i]
        start_b, _ = dated_roles[i + 1]
        if start_b < end_a:
            overlap_months = (
                (end_a.year - start_b.year) * 12 + (end_a.month - start_b.month)
            )
            if overlap_months > ROLE_OVERLAP_TOLERANCE_MONTHS:
                return True

                                                                                
    if total_months == 0:
        expert_count = sum(1 for s in skills if s.get("proficiency") == "expert")
        if expert_count >= 5:
            return True

                                                                               
    for role in career:
        company_lower = (role.get("company") or "").lower()
        role_months   = role.get("duration_months") or 0
        for firm_key, founded_year in COMPANY_FOUNDED.items():
            if firm_key in company_lower:
                max_firm_months = (CURRENT_YEAR - founded_year + 1) * 12
                if role_months > max_firm_months:
                    return True

                                                                                    
                                                                           
                                                                                 
                                                                             
                                                                                   
    if stated_yoe >= 10 and total_months >= 24:
        actual_yoe_from_career = total_months / 12.0
        if stated_yoe - actual_yoe_from_career > 6.0:
            return True

                                                                                
                                                                             
    for role in career:
        company_lower = (role.get("company") or "").lower()
        for fake_name in FICTIONAL_COMPANIES:
            if fake_name in company_lower:
                return True

                                                                               
                                                                              
                                                                       
    if career:
        current_title = (career[0].get("title") or "").lower()
        is_junior_current = (
            current_title.startswith("junior ")
            or " junior " in " " + current_title + " "
        )
        if is_junior_current:
            actual_yoe = total_months / 12.0
            effective_yoe = max(actual_yoe, stated_yoe)
            if effective_yoe >= JUNIOR_TITLE_SENIOR_YOE_THRESHOLD:
                return True

    return False
