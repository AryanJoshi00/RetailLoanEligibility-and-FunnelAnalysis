"""Edge-value tests for the engine. Run:  python test_engine.py   (or: pytest)"""
import copy
import random
from types import SimpleNamespace as A

from engine import RULES_CONFIG, decide


def app(**kw):
    base = dict(age=35, credit_score=720, dti=0.30, employment_type="Full-time",
                employment_years=5, annual_income=40000)
    base.update(kw)
    return A(**base)


def test_clean_applicant_approved():
    assert decide(app()) == ("APPROVE", [])


def test_age_edges():
    assert decide(app(age=21))[0] == "APPROVE"
    assert decide(app(age=65))[0] == "APPROVE"
    assert decide(app(age=20)) == ("DECLINE", ["AGE_OUT_OF_RANGE"])
    assert decide(app(age=66)) == ("DECLINE", ["AGE_OUT_OF_RANGE"])


def test_credit_score_edges():
    assert decide(app(credit_score=549)) == ("DECLINE", ["CREDIT_SCORE_POOR"])
    assert decide(app(credit_score=550))[0] == "REFER"      # not poor, not good enough to approve
    assert decide(app(credit_score=699))[0] == "REFER"
    assert decide(app(credit_score=700))[0] == "APPROVE"


def test_dti_edges():
    assert decide(app(dti=0.40))[0] == "APPROVE"
    assert decide(app(dti=0.41))[0] == "REFER"
    assert decide(app(dti=0.55))[0] == "REFER"
    assert decide(app(dti=0.56)) == ("DECLINE", ["HIGH_DEBT_TO_INCOME"])


def test_income_edges():
    assert decide(app(annual_income=20000))[0] == "APPROVE"
    assert decide(app(annual_income=19999)) == ("DECLINE", ["INCOME_BELOW_MINIMUM"])


def test_employment_stability():
    assert decide(app(employment_type="Part-time", employment_years=1.9)) == \
        ("DECLINE", ["INSUFFICIENT_EMPLOYMENT_STABILITY"])
    assert decide(app(employment_type="Part-time", employment_years=2))[0] == "APPROVE"
    assert decide(app(employment_type="Full-time", employment_years=0))[0] == "APPROVE"


def test_all_reasons_collected():
    d, r = decide(app(age=70, credit_score=500, dti=0.9, employment_type="Unemployed",
                      employment_years=0, annual_income=1000))
    assert d == "DECLINE" and len(r) == 5


def test_config_is_really_configurable():
    cfg = copy.deepcopy(RULES_CONFIG)
    cfg["dti"]["decline_above"] = 0.60
    assert decide(app(dti=0.58))[0] == "DECLINE"
    assert decide(app(dti=0.58), cfg)[0] == "REFER"
    assert RULES_CONFIG["dti"]["decline_above"] == 0.55      # original untouched


def reference(a):
    """Independent hardcoded version, used only to cross-check decide()."""
    r = []
    if a.age < 21 or a.age > 65: r.append("AGE_OUT_OF_RANGE")
    if a.credit_score < 550: r.append("CREDIT_SCORE_POOR")
    if a.dti > 0.55: r.append("HIGH_DEBT_TO_INCOME")
    if a.employment_type in ("Part-time", "Self-employed", "Unemployed") and a.employment_years < 2:
        r.append("INSUFFICIENT_EMPLOYMENT_STABILITY")
    if a.annual_income < 20000: r.append("INCOME_BELOW_MINIMUM")
    if r: return "DECLINE", r
    return ("APPROVE", r) if a.credit_score >= 700 and a.dti <= 0.40 else ("REFER", r)


def test_matches_hardcoded_reference_on_random_and_edge_inputs():
    rng = random.Random(1)
    edges = dict(age=[20, 21, 65, 66], credit_score=[549, 550, 699, 700],
                 dti=[0.40, 0.41, 0.55, 0.56], employment_years=[1.99, 2],
                 annual_income=[19999, 20000])
    types = ["Full-time", "Part-time", "Self-employed", "Unemployed"]
    n = 0
    for _ in range(100_000):
        kw = dict(age=rng.choice(edges["age"]) if rng.random() < .3 else rng.uniform(18, 75),
                  credit_score=rng.choice(edges["credit_score"]) if rng.random() < .3 else rng.uniform(300, 850),
                  dti=rng.choice(edges["dti"]) if rng.random() < .3 else rng.uniform(0, .9),
                  employment_type=rng.choice(types),
                  employment_years=rng.choice(edges["employment_years"]) if rng.random() < .3 else rng.uniform(0, 20),
                  annual_income=rng.choice(edges["annual_income"]) if rng.random() < .3 else rng.uniform(1000, 90000))
        assert decide(app(**kw)) == reference(app(**kw)), kw
        n += 1
    return n


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        out = t()
        print(f"ok  {t.__name__}" + (f"  ({out:,} cases)" if out else ""))
    print(f"\n{len(tests)} tests passed")
