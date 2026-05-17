"""Automatic data quality report: missing values, duplicates, abnormal values, and dtypes."""
from __future__ import annotations
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = PROJECT_ROOT / "output" / "reports"

def build_quality_summary(df: pd.DataFrame) -> dict:
    total_rows = len(df)
    missing_counts = df.isna().sum()
    missing_rates = (missing_counts / total_rows * 100).round(2) if total_rows else missing_counts
    abnormal = {}
    if "pm25" in df.columns:
        abnormal["negative_pm25"] = int((pd.to_numeric(df["pm25"], errors="coerce") < 0).sum())
    if "pm10" in df.columns:
        abnormal["negative_pm10"] = int((pd.to_numeric(df["pm10"], errors="coerce") < 0).sum())
    if "humidity" in df.columns:
        h = pd.to_numeric(df["humidity"], errors="coerce")
        abnormal["humidity_out_of_range"] = int(((h < 0) | (h > 100)).sum())
    if "cloud_cover" in df.columns:
        c = pd.to_numeric(df["cloud_cover"], errors="coerce")
        abnormal["cloud_cover_out_of_range"] = int(((c < 0) | (c > 100)).sum())
    return {
        "total_rows": total_rows,
        "total_columns": len(df.columns),
        "duplicate_count": int(df.duplicated().sum()),
        "city_count": int(df["city"].nunique()) if "city" in df.columns else 0,
        "missing_counts": missing_counts.to_dict(),
        "missing_rates": missing_rates.to_dict(),
        "abnormal_checks": abnormal,
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
    }

def write_quality_report(df: pd.DataFrame, output_path: str | Path | None = None) -> Path:
    summary = build_quality_summary(df)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = Path(output_path) if output_path else REPORT_DIR / "data_quality_report.md"
    lines = ["# Data Quality Report", "", "## 1. Basic Dataset Information", "",
             f"- Total records: **{summary['total_rows']}**",
             f"- Total columns: **{summary['total_columns']}**",
             f"- Number of cities: **{summary['city_count']}**",
             f"- Duplicate records: **{summary['duplicate_count']}**", "",
             "## 2. Missing Values", "", "| Column | Missing Count | Missing Rate (%) |", "|---|---:|---:|"]
    for col in sorted(summary["missing_counts"].keys()):
        lines.append(f"| {col} | {summary['missing_counts'][col]} | {summary['missing_rates'][col]} |")
    lines += ["", "## 3. Abnormal Value Checks", "", "| Check Item | Count |", "|---|---:|"]
    for key, value in summary["abnormal_checks"].items():
        lines.append(f"| {key} | {value} |")
    lines += ["", "## 4. Data Types", "", "| Column | Data Type |", "|---|---|"]
    for col, dtype in summary["dtypes"].items():
        lines.append(f"| {col} | {dtype} |")
    lines += ["", "## 5. Interpretation", "",
              "This report supports preprocessing and data quality management before EDA, modeling, and visualization."]
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path
