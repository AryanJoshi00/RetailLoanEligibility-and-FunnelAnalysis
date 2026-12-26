"""FastAPI wrapper around the eligibility rules engine.

Run:  uvicorn main:app --reload
Docs: http://127.0.0.1:8000/docs
"""
from typing import List, Literal

from fastapi import FastAPI
from pydantic import BaseModel, Field

from engine import RULES_CONFIG, decide

app = FastAPI(
    title="Loan Eligibility Decision API",
    description="Takes one applicant and returns approve / refer / decline with reason codes. "
                "Thresholds are illustrative, not any bank's real policy.",
    version="1.0.0",
)


class Applicant(BaseModel):
    age: float = Field(..., ge=0, le=120, examples=[34])
    credit_score: float = Field(..., ge=300, le=900, examples=[712])
    dti: float = Field(..., ge=0, le=5, description="Debt-to-income ratio, e.g. 0.38", examples=[0.38])
    employment_type: Literal["Full-time", "Part-time", "Self-employed", "Unemployed"]
    employment_years: float = Field(..., ge=0, le=60, examples=[5])
    annual_income: float = Field(..., ge=0, description="Dataset scale (USD)", examples=[42000])


class Decision(BaseModel):
    decision: Literal["APPROVE", "REFER", "DECLINE"]
    reason_codes: List[str]


@app.post("/decision", response_model=Decision)
def get_decision(applicant: Applicant):
    outcome, reasons = decide(applicant)
    return Decision(decision=outcome, reason_codes=reasons)


@app.get("/config")
def get_config():
    """The thresholds currently in force."""
    return RULES_CONFIG


@app.get("/health")
def health():
    return {"status": "ok"}
