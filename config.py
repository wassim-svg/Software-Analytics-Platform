from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = ROOT / "data/raw/screentime_analysis.csv"
PROCESSED = ROOT / "data/processed"
DB_PATH = PROCESSED / "analytics.db"
SCHEMA = ROOT / "database/schema.sql"
QUERIES = ROOT / "database/queries"
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"
MODELS = ROOT / "models"
EXPORT = ROOT / "dashboard/export"

SEED = 42
START, END = "2026-01-01", "2026-10-01"   # END is exclusive
TRAIN_CUTOFFS = ["2026-03-01", "2026-04-01", "2026-05-01"]
VALID_CUTOFF, TEST_CUTOFF = "2026-06-01", "2026-08-01"
