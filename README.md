# Retail loan eligibility and funnel analysis

Loan eligibility rules engine and funnel analysis on a public Kaggle bank loan dataset.

- `V2_Retail_Loan_Eligibility_and_Funnel_Analysis.ipynb` - rules engine and funnel analysis
- `loan_funnel.html` - funnel chart produced by the notebook
- `api/` - the decision rules as a FastAPI service: `uvicorn main:app --reload` (tests: `pytest`)
