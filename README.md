# CloudGuard – AI-Powered Cloud Cost & Resource Optimization Engine

Off Campus code - 6E4FVM

A portfolio-grade FinOps application for exploring cloud spend, detecting unusual expenditure, forecasting costs and surfacing optimization opportunities.

## Features
- Streamlit interactive web app and FastAPI REST API
- Synthetic AWS-style billing and resource inventory
- CSV ingestion for billing and resource records
- Isolation Forest anomaly detection
- Linear-regression 30-day baseline forecast
- Explainable resource optimization recommendations
- Estimated savings opportunities
- Optional read-only AWS Cost Explorer integration
- SQLite persistence and pytest tests

> Sample data is synthetic. Savings are estimates, not guaranteed. Recommendations are advisory and never automatically modify AWS resources.

## Run in VS Code (Windows PowerShell)
1. Extract ZIP and open the `CloudGuard` folder in VS Code.
2. Open Terminal → New Terminal.
3. Create virtual environment:
   `py -3.11 -m venv .venv`
4. Activate:
   `.\.venv\Scripts\Activate.ps1`
   If blocked: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
5. Install:
   `python -m pip install --upgrade pip`
   `pip install -r requirements.txt`
6. Create environment file:
   `Copy-Item .env.example .env`
7. Run:
   `streamlit run app.py`
8. Open `http://localhost:8501`.

The database is created automatically and sample records are seeded on first run.

## Start API
Open a second terminal, activate `.venv`, then:
`uvicorn api.main:app --reload --port 8000`

- API: http://localhost:8000/
- Health: http://localhost:8000/health
- Swagger docs: http://localhost:8000/docs

## API endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/costs/summary` | Total spend and service breakdown |
| GET | `/costs` | Cost records |
| POST | `/costs` | Add cost record |
| GET | `/resources` | Resource inventory |
| POST | `/resources` | Add resource |
| GET | `/analysis/anomalies` | Anomaly analysis |
| GET | `/analysis/forecast` | 30-day forecast |
| GET | `/recommendations` | Optimization recommendations |

## CSV imports
In the app, open **Data Center**.

Cost CSV required columns: `usage_date`, `service`, `cost`. Optional: `region`, `usage_type`, `resource_id`, `cpu_utilization`.

Resource CSV required columns: `resource_id`, `service`, `resource_type`, `monthly_cost`, `status`. Optional: `region`, `cpu_utilization`, `memory_utilization`, `environment`.

Examples are in `sample_data/`. Import replaces the corresponding dataset rather than mixing sample and uploaded records.

## Optional live AWS Cost Explorer
The app defaults to synthetic data and needs no AWS account. For live data:
1. Install AWS CLI v2.
2. Configure a profile: `aws configure --profile cloudguard-readonly`.
3. Grant least privilege for `ce:GetCostAndUsage` (Cost Explorer API).
4. Verify: `aws sts get-caller-identity --profile cloudguard-readonly`.
5. Edit `.env`:
   ```
   AWS_PROFILE=cloudguard-readonly
   AWS_REGION=us-east-1
   AWS_COST_EXPLORER_ENABLED=true
   ```
6. Restart Streamlit, visit **AWS Connection**, and import last 90 days.

Never paste credentials into source code or commit `.env`. Prefer IAM roles or temporary credentials. Cost Explorer returns aggregated billing data, not per-instance CPU metrics. For real utilization-aware recommendations, separately integrate CloudWatch metrics and resource inventory collection.

Minimal starting IAM policy for the Cost Explorer call:
```json
{
  "Version": "2012-10-17",
  "Statement": [{"Effect":"Allow","Action":["ce:GetCostAndUsage"],"Resource":"*"}]
}
```

## Tests
`pytest -q`

## Docker (optional)
Create `.env`, then run `docker compose up --build`. Open http://localhost:8501.

## How the intelligence works
- **Anomaly detection:** Isolation Forest on daily aggregated spend. An outlier is not proof of fraud or waste.
- **Forecasting:** Linear regression on historical daily spend. Baseline only; does not account for all seasonality, credits, tax or future workload changes.
- **Optimization:** transparent rules for low-CPU EC2/RDS, available EBS volumes, non-production EC2 schedules and S3 lifecycle review.
- **Savings estimates:** illustrative percentages; validate workload, AWS pricing, commitments, data retention and business constraints before action.

## Suggested production improvements
- AWS Cost and Usage Reports (CUR) through S3 and Athena
- CloudWatch CPU, memory, network and storage metrics
- Tag/account-based cost allocation
- Managed PostgreSQL, authentication and role-based access
- Budget alerts, audit logging and approval workflow
- Seasonality-aware forecasting and model evaluation
- Secrets management, backups and deployment hardening

## Demo checklist
- [ ] Start Streamlit
- [ ] Start FastAPI and open `/docs`
- [ ] Show anomalies, recommendations and forecast
- [ ] Import a custom CSV
- [ ] Run tests
- [ ] Record a 2-minute demo
- [ ] Add architecture diagram and screenshots to GitHub
- [ ] Explain the model limits and savings assumptions honestly
