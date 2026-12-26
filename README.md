Import `n8n_alerts.json` into n8n, then add your email or Slack node after **Build message**.
Set the URL to where the API runs, and add an `x-api-key` header if `API_KEY` is set.
The simulated data ends on 30 September 2026, so "last 24 hours" returns nothing against it:
replace `since` with a date such as `2026-09-01T00:00:00` for a demo. Not tested inside n8n.
