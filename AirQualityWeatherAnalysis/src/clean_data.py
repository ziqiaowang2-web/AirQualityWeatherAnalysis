import pandas as pd

AIR_RENAME = {
    "측정일시": "date", "측정일": "date", "일시": "date",
    "미세먼지": "pm10", "PM10": "pm10",
    "초미세먼지": "pm25", "PM2.5": "pm25", "PM25": "pm25",
    "오존": "o3", "O3": "o3",
    "이산화질소": "no2", "NO2": "no2",
    "일산화탄소": "co", "CO": "co",
    "아황산가스": "so2", "SO2": "so2",
}

WEATHER_RENAME = {
    "일시": "date", "날짜": "date",
    "평균기온(°C)": "avg_temp", "평균기온": "avg_temp",
    "평균 상대습도(%)": "humidity", "평균습도": "humidity",
    "평균 풍속(m/s)": "wind_speed", "평균풍속": "wind_speed",
    "일강수량(mm)": "rainfall", "강수량": "rainfall",
}

def _standardize_date(df):
    if "date" not in df.columns:
        raise ValueError("数据中没有 date 列，请检查字段名。")
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.date
    df = df.dropna(subset=["date"])
    return df

def clean_air_data(df):
    df = df.rename(columns=AIR_RENAME)
    df = _standardize_date(df)
    keep_cols = ["date", "pm10", "pm25", "o3", "no2", "co", "so2"]
    df = df[[c for c in keep_cols if c in df.columns]].copy()
    for col in ["pm10", "pm25", "o3", "no2", "co", "so2"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.drop_duplicates(subset=["date"])
    for col in ["pm10", "pm25", "o3", "no2", "co", "so2"]:
        if col in df.columns:
            df.loc[df[col] < 0, col] = pd.NA
            df[col] = df[col].fillna(df[col].median())
    print("[3] Air data cleaned:", df.shape)
    return df

def clean_weather_data(df):
    df = df.rename(columns=WEATHER_RENAME)
    df = _standardize_date(df)
    keep_cols = ["date", "avg_temp", "humidity", "wind_speed", "rainfall"]
    df = df[[c for c in keep_cols if c in df.columns]].copy()
    for col in ["avg_temp", "humidity", "wind_speed", "rainfall"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
            df[col] = df[col].fillna(df[col].median())
    df = df.drop_duplicates(subset=["date"])
    print("[4] Weather data cleaned:", df.shape)
    return df
