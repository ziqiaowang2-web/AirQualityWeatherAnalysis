import pandas as pd

def create_air_quality_grade(df):
    def grade_pm25(value):
        if value <= 15:
            return "Good"
        elif value <= 35:
            return "Normal"
        elif value <= 75:
            return "Bad"
        return "Very Bad"
    df["air_grade"] = df["pm25"].apply(grade_pm25)
    return df

def create_risk_score(df):
    # 课程项目用的自定义风险指数：污染物越高、风速/降雨越低，风险越高。
    score = (
        df["pm25"] * 0.45 +
        df["pm10"] * 0.25 +
        df["no2"] * 300 +
        df["co"] * 8 -
        df["wind_speed"] * 2 -
        df["rainfall"] * 0.5
    )
    df["risk_score"] = score.round(2)
    return df

def integrate_data(air_df, weather_df):
    merged = pd.merge(air_df, weather_df, on="date", how="inner")
    merged = create_air_quality_grade(merged)
    merged = create_risk_score(merged)
    print("[5] Data integrated:", merged.shape)
    return merged
