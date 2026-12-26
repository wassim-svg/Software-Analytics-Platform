# Data strategy

## Two sources, never mixed
- **Real (CSV):** descriptive screen-time analysis of 8 third-party apps.
- **Synthetic (simulator):** one fictional software product with users, sessions, events,
  transactions, API requests and errors. Required because the CSV has none of these.

Results on synthetic data show that the method and code work. They are not findings about real users.

## KPI definitions
Product (business engagement):
- DAU / MAU: distinct users with at least one session in the day / trailing 30 days.
- Week-N retention: share of a signup-week cohort active in days 7N to 7N+6 after signup.
- Churn: user active in the previous 30 days with no session in the next 30.
- Feature adoption: active users of a feature / all active users, same period.
- Funnel conversion: users reaching step k in order within 7 days / users at step 1.

Performance (system health), reported separately:
- Error rate: 5xx responses / all requests (4xx tracked separately).
- Latency: p50, p95, p99 per endpoint.
- Availability: share of five-minute health checks that succeed.

## Anomaly detection
Baseline: rolling median and MAD on p95 latency; a binomial control limit for error rate.
Isolation Forest is compared against this baseline on incidents injected by the simulator.

## Leakage rules
Features use only data before the prediction cutoff, labels only data after it.
Train, validation and test are split by cutoff date, never randomly.
Metrics: PR-AUC, recall at top 10%, calibration; compared with a recency-only baseline.
