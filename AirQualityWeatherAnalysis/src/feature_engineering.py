"""Data cleaning, normalization, and custom environmental risk score."""
from __future__ import annotations
import numpy as np
import pandas as pd

POLLUTION_COLS = ["pm25", "pm10", "o3", "no2", "so2", "co", "european_aqi"]
WEATHER_COLS = ["temperature", "humidity", "wind_speed", "precipitation", "cloud_cover"]

def clean_environment_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in ["time", "weather_time", "air_time"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")
    numeric_cols = [
        "temperature", "humidity", "precipitation", "rain", "cloud_cover",
        "pressure_msl", "surface_pressure", "wind_speed", "wind_direction",
        "wind_gusts", "apparent_temperature", "european_aqi", "us_aqi",
        "pm10", "pm25", "co", "no2", "so2", "o3", "aod", "dust", "uv_index",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.drop_duplicates()
    for col in ["precipitation", "rain", "wind_speed", "wind_gusts", "pm10", "pm25", "co", "no2", "so2", "o3", "dust", "uv_index", "european_aqi", "us_aqi"]:
        if col in df.columns:
            df.loc[df[col] < 0, col] = np.nan
    if "humidity" in df.columns:
        df.loc[(df["humidity"] < 0) | (df["humidity"] > 100), "humidity"] = np.nan
    if "cloud_cover" in df.columns:
        df.loc[(df["cloud_cover"] < 0) | (df["cloud_cover"] > 100), "cloud_cover"] = np.nan
    return df

def minmax_scale(series: pd.Series) -> pd.Series:
    series = pd.to_numeric(series, errors="coerce")
    min_val, max_val = series.min(), series.max()
    if pd.isna(min_val) or pd.isna(max_val) or max_val == min_val:
        return pd.Series([0.0] * len(series), index=series.index)
    return (series - min_val) / (max_val - min_val)

def add_normalized_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in POLLUTION_COLS + WEATHER_COLS:
        if col in df.columns:
            df[f"norm_{col}"] = minmax_scale(df[col])
    return df

def add_risk_score(df: pd.DataFrame) -> pd.DataFrame:
    df = add_normalized_features(df.copy())
    pm25 = df.get("norm_pm25", 0)
    pm10 = df.get("norm_pm10", 0)
    o3 = df.get("norm_o3", 0)
    no2 = df.get("norm_no2", 0)
    humidity = df.get("norm_humidity", 0)
    precipitation = df.get("precipitation", 0)
    low_wind_risk = 1 - df["norm_wind_speed"] if "norm_wind_speed" in df.columns else 0
    rain_cleaning_effect = np.where(pd.to_numeric(precipitation, errors="coerce").fillna(0) > 0, 0.10, 0.0)
    raw_score = 0.35*pm25 + 0.25*pm10 + 0.15*o3 + 0.10*no2 + 0.10*low_wind_risk + 0.05*humidity - rain_cleaning_effect
    df["risk_score"] = (raw_score.clip(lower=0, upper=1) * 100).round(2)
    df["risk_level"] = np.select(
        [df["risk_score"] < 30, (df["risk_score"] >= 30) & (df["risk_score"] < 60), df["risk_score"] >= 60],
        ["Low", "Medium", "High"],
        default="Unknown",
    )
    return df

def prepare_environment_data(df: pd.DataFrame) -> pd.DataFrame:
    return add_risk_score(clean_environment_dataframe(df))
