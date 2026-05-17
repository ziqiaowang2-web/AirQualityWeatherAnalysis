"""Exploratory Data Analysis figure generation."""
from __future__ import annotations
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
PROJECT_ROOT = Path(__file__).resolve().parents[1]
FIGURE_DIR = PROJECT_ROOT / "output" / "figures"

def save_bar_chart(df, x, y, title, filename):
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    path = FIGURE_DIR / filename
    plot_df = df[[x, y]].dropna().sort_values(y, ascending=False)
    plt.figure(figsize=(10, 5))
    sns.barplot(data=plot_df, x=x, y=y)
    plt.title(title); plt.xticks(rotation=30); plt.tight_layout(); plt.savefig(path, dpi=150); plt.close()
    return path

def save_correlation_heatmap(df, filename="correlation_heatmap.png"):
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    path = FIGURE_DIR / filename
    cols = ["temperature", "humidity", "wind_speed", "precipitation", "pm25", "pm10", "o3", "no2", "so2", "co", "european_aqi", "risk_score"]
    cols = [c for c in cols if c in df.columns]
    plt.figure(figsize=(11, 8))
    sns.heatmap(df[cols].corr(numeric_only=True), annot=True, fmt=".2f", cmap="coolwarm")
    plt.title("Correlation Between Weather, Air Quality, and Risk Score")
    plt.tight_layout(); plt.savefig(path, dpi=150); plt.close()
    return path

def save_scatter_plot(df, x, y, title, filename, hue="city"):
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    path = FIGURE_DIR / filename
    plt.figure(figsize=(8, 6))
    sns.scatterplot(data=df, x=x, y=y, hue=hue if hue in df.columns else None)
    plt.title(title); plt.tight_layout(); plt.savefig(path, dpi=150); plt.close()
    return path

def run_eda(df: pd.DataFrame):
    paths = []
    if {"city", "pm25"}.issubset(df.columns): paths.append(save_bar_chart(df, "city", "pm25", "PM2.5 Comparison by City", "pm25_by_city.png"))
    if {"city", "pm10"}.issubset(df.columns): paths.append(save_bar_chart(df, "city", "pm10", "PM10 Comparison by City", "pm10_by_city.png"))
    if {"city", "risk_score"}.issubset(df.columns): paths.append(save_bar_chart(df, "city", "risk_score", "Environmental Risk Score by City", "risk_score_by_city.png"))
    paths.append(save_correlation_heatmap(df))
    if {"wind_speed", "pm25"}.issubset(df.columns): paths.append(save_scatter_plot(df, "wind_speed", "pm25", "Wind Speed vs PM2.5", "wind_speed_vs_pm25.png"))
    if {"humidity", "pm25"}.issubset(df.columns): paths.append(save_scatter_plot(df, "humidity", "pm25", "Humidity vs PM2.5", "humidity_vs_pm25.png"))
    return paths

if __name__ == "__main__":
    from etl_pipeline import load_processed_current
    print(run_eda(load_processed_current()))
