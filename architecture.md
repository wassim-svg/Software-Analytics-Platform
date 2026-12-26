# Technical architecture

```mermaid
flowchart LR
  CSV[Screen-time CSV] --> Q[Quality checks]
  SIM[Seeded event simulator] --> API[Ingestion API, JSON]
  API --> Q
  Q --> DB[(SQLite)]
  DB --> SQL[KPI, cohort, funnel SQL]
  DB --> ML[scikit-learn models]
  SQL --> BI[Power BI]
  ML --> BI
  SQL --> N8N[n8n alerts, optional]
```

SQLite keeps setup to zero; moving to PostgreSQL requires porting the schema types and date functions.

| Module | Folder | Done when | Status |
|---|---|---|---|
| 1 Ingestion and quality | src, pipelines | tests pass, report generated | done |
| 2 Database schema | database | constraints tested | done |
| 3 Simulator and ingestion API | src, api | same seed gives same data | done |
| 4 KPI, cohort, funnel SQL | database | matches hand-computed fixtures | done |
| 5 Performance monitoring | src | injected incidents detected | done |
| 6 Machine learning | models, notebooks | time-based split beats baseline | done |
| 7 Power BI, automation, reports | dashboard, automation, reports | KPIs reconcile with SQL | code done; .pbix to build |
