from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"

# Capas
RAW_DIR = DATA_DIR / "raw"
CLEAN_DIR = DATA_DIR / "clean"
ANALYTICS_DIR = DATA_DIR / "analytics"

# Raw
ORIGINAL_PATH = RAW_DIR / "original" / "transactions.csv"
DIRTY_PATH = RAW_DIR / "with_errors" / "transactions_dirty.csv"

# Clean
CLEAN_PARQUET_PATH = CLEAN_DIR / "transactions" / "transactions_clean.parquet"
REJECTED_PATH = CLEAN_DIR / "rejected" / "transactions_rejected.csv"
REPORT_PATH = CLEAN_DIR / "reports" / "data_quality_report.txt"