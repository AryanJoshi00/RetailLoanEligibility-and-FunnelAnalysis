"""Rules engine for retail loan eligibility.

Every threshold lives in RULES_CONFIG. decide() only reads from it, so a policy
change is a number edit, not a logic change. This is the same logic as the
notebook (Section 1), moved out so the API and the notebook share one source.
"""

RULES_CONFIG = {
    "age":          {"min": 21, "max": 65},
    "credit_score": {"decline_below": 550, "approve_at_or_above": 700},
    "dti":          {"decline_above": 0.55, "approve_at_or_below": 0.40},
    "employment":   {"stability_check_types": ["Part-time", "Self-employed", "Unemployed"],
                     "min_years": 2},
    "income":       {"minimum": 20000},
}


def decide(a, cfg=RULES_CONFIG):
    """Score one applicant. `a` needs attributes: age, credit_score, dti,
    employment_type, employment_years, annual_income.
    Returns (decision, reason_codes)."""
    reasons = []

    if not cfg["age"]["min"] <= a.age <= cfg["age"]["max"]:
        reasons.append("AGE_OUT_OF_RANGE")
    if a.credit_score < cfg["credit_score"]["decline_below"]:
        reasons.append("CREDIT_SCORE_POOR")
    if a.dti > cfg["dti"]["decline_above"]:
        reasons.append("HIGH_DEBT_TO_INCOME")
    emp = cfg["employment"]
    if a.employment_type in emp["stability_check_types"] and a.employment_years < emp["min_years"]:
        reasons.append("INSUFFICIENT_EMPLOYMENT_STABILITY")
    if a.annual_income < cfg["income"]["minimum"]:
        reasons.append("INCOME_BELOW_MINIMUM")

    if reasons:
        return "DECLINE", reasons
    if (a.credit_score >= cfg["credit_score"]["approve_at_or_above"]
            and a.dti <= cfg["dti"]["approve_at_or_below"]):
        return "APPROVE", reasons
    return "REFER", reasons
