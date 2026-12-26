"""Run the whole platform: python -m pipelines.run_all"""
import pandas as pd
from src import performance as perf, reporting as rp
from src.config import RAW_CSV, DB_PATH, START, END
from src.database import build, query
from src.export import export
from src.ml import churn, engagement, segment
from src.simulator import generate
from pipelines.run_quality import main as quality_report


def main(n_users: int = 2000):
    print("1/6 data quality")
    quality_report()
    print("2/6 simulate and load")
    con = build(generate(n_users), RAW_CSV, DB_PATH)
    print("3/6 product analytics")
    span = {"start": START, "end": END}
    dau = query(con, "dau_mau", **span)
    nr = query(con, "new_returning")
    cohorts = query(con, "cohort_retention", end=END)
    funnel = query(con, "funnel", end=END)
    funnel["conversion_from_previous"] = (funnel.users / funnel.users.shift()).fillna(1).round(3)
    funnel["drop_off"] = (1 - funnel.conversion_from_previous).round(3)
    adoption = query(con, "feature_adoption")
    print("4/6 performance")
    endpoints = query(con, "endpoint_performance")
    hours = perf.hourly(con)
    incidents = pd.read_sql_query("SELECT * FROM injected_incidents", con)
    stat, forest = perf.statistical_flags(hours), perf.forest_flags(hours)
    detection = pd.DataFrame([{"method": "rolling MAD + binomial", **perf.evaluate(hours, stat, incidents)},
                              {"method": "isolation forest", **perf.evaluate(hours, forest, incidents)}])
    hours.assign(statistical=stat, forest=forest).to_csv(DB_PATH.parent / "hourly_health.csv", index=False)
    print("5/6 machine learning")
    scores, importance, current, meta = churn(con)
    eng = engagement(con)
    current, segments, silhouette = segment(current)
    print("6/6 reports and Power BI export")
    export(con, current)

    rp.write("product_analytics", "Product analytics report", [
        "## Active users", rp.line(dau, "day", ["dau", "mau"], "active_users", "DAU and MAU"),
        "## New and returning users", rp.table(nr),
        "## Conversion funnel", rp.table(funnel),
        "## Feature adoption (share of monthly active users)",
        rp.line(adoption.pivot(index="month", columns="feature", values="adoption").reset_index()
                .assign(month=lambda d: d.month + "-01"), "month",
                sorted(adoption.feature.unique()), "feature_adoption", "Feature adoption")])
    rp.write("user_behaviour", "User behaviour report", [
        "## Session duration", rp.table(query(con, "session_duration")),
        "## Most common journeys", rp.table(query(con, "journeys")),
        f"## Segments (KMeans, silhouette {silhouette:.2f})", "Medians per segment:", rp.table(segments),
        "## Engagement prediction (mean absolute error, sessions per 30 days)", rp.table(eng)])
    rp.write("retention_churn", "Retention and churn report", [
        "## Cohort retention", rp.heatmap(cohorts, "cohort_retention"),
        "## Churn models",
        "Churn: active in the 30 days before the cutoff, no session in the 30 days after. "
        f"Test cutoff churn rate: {meta['test_churn_rate']:.1%} of {meta['test_users']} users.",
        rp.table(scores), f"## What {meta['best']} relies on (permutation importance, validation)",
        rp.table(importance.rename("pr_auc_drop").rename_axis("feature").reset_index())])
    rp.write("application_performance", "Application performance report", [
        "## Endpoints", rp.table(endpoints), "## HTTP status codes", rp.table(query(con, "status_codes")),
        "## Availability", rp.table(query(con, "availability")),
        "## Hourly trend", rp.line(hours, "hour", ["p95_ms"], "p95_trend", "Hourly p95 response time (ms)"),
        rp.line(hours, "hour", ["requests", "errors"], "volume_errors", "Hourly requests and 5xx errors"),
        "## Anomaly detection against injected incidents", rp.table(detection),
        "Precision is per flagged hour; an incident counts as found if any of its hours is flagged."])

    best_test = scores[(scores.split == "test") & (scores.model == meta["best"])].iloc[0]
    base = scores[scores.model == "baseline_recency"].iloc[0]
    weakest = funnel.iloc[1:].sort_values("conversion_from_previous").iloc[0]
    slowest = endpoints.sort_values("p95_ms", ascending=False).iloc[0]
    rp.write("recommendations", "Product improvement recommendations", [
        f"1. **Funnel:** the weakest step is `{weakest['name']}` ({weakest.conversion_from_previous:.0%} "
        "of the previous step). Test one change there and measure it with an A/B test.",
        f"2. **Retention:** PR-AUC on the test cutoff is {best_test.pr_auc:.2f} for the model and "
        f"{base.pr_auc:.2f} for recency alone. Use the model only if that gain justifies maintaining it.",
        f"3. **Performance:** `{slowest.endpoint}` has the highest p95 ({slowest.p95_ms:.0f} ms). Profile it first.",
        "4. **Monitoring:** review every alert against the incident log and tune thresholds on a period "
        "separate from the one used for reporting."])
    medians = pd.read_sql_query("SELECT * FROM screentime_records", con).groupby("app_name")[
        "usage_minutes"].median().sort_values(ascending=False).reset_index()
    rp.write("screentime", "Screen-time analysis (supplied CSV)", [
        rp.bars(medians, "app_name", "usage_minutes", "screentime", "Median usage minutes per record"),
        rp.table(medians), "Descriptive only; see [data quality](data_quality.md)."], synthetic=False)
    con.close()
    print(scores.to_string(index=False))
    print(eng.to_string(index=False))
    print(detection.to_string(index=False))
    print(funnel.to_string(index=False))


if __name__ == "__main__":
    main()
