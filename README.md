# Retail loan eligibility and funnel analysis

A personal practice project on a public Kaggle bank loan dataset. It is not affiliated with any bank, and the thresholds are examples, not any bank's real policy.

- `V2_Retail_Loan_Eligibility_and_Funnel_Analysis.ipynb` - rules engine and funnel analysis
- `loan_funnel.html` - funnel chart produced by the notebook
- `api/` - the decision rules as a FastAPI service: `uvicorn main:app --reload` (tests: `pytest`)
