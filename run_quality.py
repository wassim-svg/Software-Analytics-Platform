"""Run: python -m pipelines.run_quality"""
from pathlib import Path
from src.quality import load, validate, summarise, app_profile

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    df = validate(load(ROOT / "data/raw/screentime_analysis.csv"))
    s = summarise(df)
    (ROOT / "data/processed").mkdir(parents=True, exist_ok=True)
    df.to_csv(ROOT / "data/processed/screentime_checked.csv", index=False)

    lines = ["# Data-quality report: screentime_analysis.csv", "", "| Check | Result |", "|---|---|"]
    lines += [f"| {k.replace('_', ' ')} | {v} |" for k, v in s.items()]
    lines += ["", "## Median per record, by app", "",
              "| App | Usage (min) | Notifications | Times opened |", "|---|---|---|---|"]
    lines += [f"| {a} | {r.usage_minutes:g} | {r.notifications:g} | {r.times_opened:g} |"
              for a, r in app_profile(df).iterrows()]
    lines += ["", "## Limitations", "",
              "- No user, session or event identifier: DAU/MAU, retention, churn and funnels cannot be computed.",
              "- No errors, response times or HTTP data: application performance cannot be assessed.",
              "- Repeated (date, app) rows are unexplained (several users, devices or a faulty export). They are flagged, not summed.",
              "- Provenance is not documented. Treat findings as descriptive only.", ""]
    (ROOT / "reports/data_quality.md").write_text("\n".join(lines), encoding="utf-8")
    print(s)


if __name__ == "__main__":
    main()
