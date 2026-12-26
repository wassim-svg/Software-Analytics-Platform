# Software Product & Application Performance Analytics Platform

Product analytics, application monitoring, SQL, machine learning and BI for a fictional
subscription SaaS product.

![tests](https://github.com/wassim-svg/software-analytics-platform/actions/workflows/ci.yml/badge.svg)

> **About the data.** Users, sessions, events, payments, API requests, errors and incidents are
> **synthetic**, produced by a seeded simulator. The results show that the pipeline works; they say
> nothing about real users. A small screen-time CSV is analysed separately and never mixed in.

## What it does

| Area | Content |
|---|---|
| Product | DAU/MAU, new vs returning, funnel and drop-off, feature adoption, journeys, session length |
| Retention | weekly cohorts, churn prediction, engagement prediction, segmentation |
| Performance | latency percentiles, 5xx/4xx rates, volume, availability, anomaly detection |
| Engineering | SQLite schema with constraints, FastAPI ingestion, tests, CI |
| Delivery | Markdown reports, Power BI export and DAX measures, n8n workflow |

```mermaid
flowchart LR
  SIM[Seeded simulator] --> DB[(SQLite)]
  CSV[Screen-time CSV] --> Q[Quality checks] --> DB
  APP[API clients] --> API[FastAPI] --> DB
  DB --> SQL[SQL KPIs] --> REP[Reports and Power BI]
  DB --> ML[scikit-learn] --> REP
  API --> N8N[n8n alerts]
```

## Quick start

Python 3.12.

```bash
git clone https://github.com/wassim-svg/software-analytics-platform.git
cd software-analytics-platform
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pipelines.run_all        # builds the database, models, reports and BI export
python -m pytest
uvicorn api.main:app               # API docs at http://localhost:8000/docs
```

## Results (seed 42, synthetic data)

| Question | Result |
|---|---|
| Weakest funnel step | pricing to checkout: 41% continue |
| Churn model, test PR-AUC | 0.46, against 0.45 for a recency-only rule |
| Engagement, test MAE (sessions per 30 days) | 2.60, against 2.76 for "same as last month" |
| Anomaly detection, rolling MAD + binomial | 6/6 injected incidents, 68% hourly precision |
| Anomaly detection, Isolation Forest | 3/6 incidents, 86% hourly precision |

**Reading these honestly:** the churn model barely beats the simple rule, so the rule is a
reasonable choice. The statistical detector finds every incident but raises more false alarms.

Reports: [product](reports/product_analytics.md) ·
[behaviour](reports/user_behaviour.md) ·
[retention and churn](reports/retention_churn.md) ·
[performance](reports/application_performance.md) ·
[data quality](reports/data_quality.md) ·
[screen time](reports/screentime.md) ·
[recommendations](reports/recommendations.md)

## Method

- **Churn:** active in the 30 days before a cutoff, no session in the 30 days after.
- **No temporal leakage:** training cutoffs March to May, validation June, test August. Features
  use only earlier data, and a test deletes the future to prove they do not change.
- **Model choice:** Logistic Regression, Random Forest and Gradient Boosting, selected on
  validation PR-AUC.
- **Product and system metrics are kept separate:** engagement is not application health.

More: [architecture](docs/architecture.md), [data strategy](docs/data_strategy.md).

## Structure

```
api/          FastAPI service
automation/   n8n workflow
dashboard/    DAX measures, theme, Power BI build guide
data/         raw CSV; generated files go to data/processed
database/     schema and analytical SQL (cohort, funnel, window functions)
docs/         architecture and data strategy
models/       trained model (generated)
notebooks/    exploration
pipelines/    entry points
reports/      generated reports and figures
src/          simulator, features, ML, monitoring, export
tests/        unit and integration tests
```
