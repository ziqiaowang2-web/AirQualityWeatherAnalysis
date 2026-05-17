import streamlit as st
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "processed" / "seoul_air_weather_merged.csv"
FIG_DIR = BASE_DIR / "output" / "figures"

st.set_page_config(page_title="Seoul Air Quality Analysis", layout="wide")
st.title("Seoul Air Quality and Weather Fusion Analysis")
st.write("基于多源数据融合的首尔空气质量风险预测与可视化分析系统")

if not DATA_PATH.exists():
    st.warning("请先运行：python src/main.py 生成处理后的数据。")
    st.stop()

df = pd.read_csv(DATA_PATH)
st.subheader("整合后的数据预览")
st.dataframe(df.head(30), use_container_width=True)

col1, col2, col3 = st.columns(3)
col1.metric("Records", len(df))
col2.metric("Average PM2.5", round(df["pm25"].mean(), 2))
col3.metric("Average Risk Score", round(df["risk_score"].mean(), 2))

st.subheader("空气质量等级分布")
st.bar_chart(df["air_grade"].value_counts())

st.subheader("主要图表")
for img in ["01_pm_trend.png", "02_correlation_heatmap.png", "03_air_grade_distribution.png", "04_wind_pm25_scatter.png"]:
    path = FIG_DIR / img
    if path.exists():
        st.image(str(path), caption=img, use_container_width=True)
