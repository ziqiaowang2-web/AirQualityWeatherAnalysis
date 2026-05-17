"""Statistical analysis: compare PM2.5 under low-wind and high-wind conditions."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = PROJECT_ROOT / "output" / "reports"

def wind_speed_pm25_analysis(df: pd.DataFrame, threshold: float = 10.0) -> dict:
    data = df.dropna(subset=["wind_speed", "pm25"]).copy()
    data["wind_group"] = data["wind_speed"].apply(lambda x: "High Wind" if x >= threshold else "Low Wind")
    group_stats = data.groupby("wind_group")["pm25"].agg(["count", "mean", "std"]).round(3)
    p_value = None
    try:
        from scipy.stats import ttest_ind
        low = data.loc[data["wind_group"] == "Low Wind", "pm25"]
        high = data.loc[data["wind_group"] == "High Wind", "pm25"]
        if len(low) >= 2 and len(high) >= 2:
            _, p_value = ttest_ind(low, high, equal_var=False, nan_policy="omit")
    except Exception:
        p_value = None
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORT_DIR / "statistical_analysis.md"
    lines = ["# Statistical Analysis: Wind Speed and PM2.5", "", "## Research Question", "", "Is PM2.5 lower when wind speed is high?", "", "## Group Definition", "", f"- Low Wind: wind_speed < {threshold} km/h", f"- High Wind: wind_speed >= {threshold} km/h", "", "## Group Statistics", "", group_stats.to_markdown(), ""]
    if p_value is not None:
        lines += ["## Welch's t-test", "", f"- p-value: **{p_value:.5f}**", "", "If p-value is below 0.05, the difference can be considered statistically significant."]
    else:
        lines.append("Welch's t-test was not performed because there were not enough samples or scipy was unavailable.")
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return {"group_stats": group_stats, "p_value": p_value, "report_path": report_path}

if __name__ == "__main__":
    from etl_pipeline import load_processed_hourly
    print(wind_speed_pm25_analysis(load_processed_hourly())["group_stats"])
