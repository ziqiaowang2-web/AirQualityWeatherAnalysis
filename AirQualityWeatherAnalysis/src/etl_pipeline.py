"""ETL pipeline: Extract APIs, Transform data, Load CSV and reports."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
from openmeteo_fusion_api import get_current_city_environment_data, get_hourly_city_environment_data
from feature_engineering import prepare_environment_data
from data_quality_report import write_quality_report

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"
REPORT_DIR = PROJECT_ROOT / "output" / "reports"

def run_current_etl() -> pd.DataFrame:
    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    df = prepare_environment_data(get_current_city_environment_data())
    df.to_csv(DATA_PROCESSED / "current_city_environment.csv", index=False, encoding="utf-8-sig")
    write_quality_report(df, REPORT_DIR / "current_data_quality_report.md")
    return df

def run_hourly_etl() -> pd.DataFrame:
    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    df = prepare_environment_data(get_hourly_city_environment_data())
    df.to_csv(DATA_PROCESSED / "hourly_city_environment.csv", index=False, encoding="utf-8-sig")
    write_quality_report(df, REPORT_DIR / "hourly_data_quality_report.md")
    return df

def load_processed_current() -> pd.DataFrame:
    path = DATA_PROCESSED / "current_city_environment.csv"
    return pd.read_csv(path) if path.exists() else run_current_etl()

def load_processed_hourly() -> pd.DataFrame:
    path = DATA_PROCESSED / "hourly_city_environment.csv"
    return pd.read_csv(path) if path.exists() else run_hourly_etl()

if __name__ == "__main__":
    print(run_current_etl().head())
    print(run_hourly_etl().head())
