import streamlit as st
import pandas as pd

from realtime_weather import get_current_weather, get_hourly_weather, get_daily_weather


st.set_page_config(
    page_title="Seoul Weather Dashboard",
    layout="wide"
)

st.title("서울시 실시간 날씨 데이터 분석")
st.caption("Seoul Real-time Weather Dashboard based on Open-Meteo API")


@st.cache_data(ttl=600)
def load_weather_data():
    current = get_current_weather()
    hourly = get_hourly_weather()
    daily = get_daily_weather()
    return current, hourly, daily


try:
    current, hourly_df, daily_df = load_weather_data()

    st.subheader("현재 날씨 정보")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Temperature", f"{current.get('temperature_2m')} ℃")
    col2.metric("Humidity", f"{current.get('relative_humidity_2m')} %")
    col3.metric("Wind Speed", f"{current.get('wind_speed_10m')} km/h")
    col4.metric("Precipitation", f"{current.get('precipitation')} mm")

    col5, col6, col7, col8 = st.columns(4)
    col5.metric("Apparent Temp", f"{current.get('apparent_temperature')} ℃")
    col6.metric("Cloud Cover", f"{current.get('cloud_cover')} %")
    col7.metric("Pressure MSL", f"{current.get('pressure_msl')} hPa")
    col8.metric("Wind Direction", f"{current.get('wind_direction_10m')} °")

    st.info(f"Current Weather Time: {current.get('time')}")

    st.subheader("시간별 날씨 데이터")
    st.dataframe(hourly_df.head(24), use_container_width=True)

    st.subheader("향후 24시간 온도 변화")
    hourly_temp = hourly_df[["time", "temperature_2m"]].head(24)
    st.line_chart(hourly_temp.set_index("time"))

    st.subheader("향후 24시간 습도 변화")
    hourly_humidity = hourly_df[["time", "relative_humidity_2m"]].head(24)
    st.line_chart(hourly_humidity.set_index("time"))

    st.subheader("향후 24시간 풍속 변화")
    hourly_wind = hourly_df[["time", "wind_speed_10m"]].head(24)
    st.line_chart(hourly_wind.set_index("time"))

    st.subheader("일별 날씨 예보")
    st.dataframe(daily_df, use_container_width=True)

    st.subheader("일별 최고/최저 기온")
    daily_temp = daily_df[["time", "temperature_2m_max", "temperature_2m_min"]]
    st.line_chart(daily_temp.set_index("time"))

except Exception as e:
    st.error("날씨 데이터를 불러오는 중 오류가 발생했습니다.")
    st.exception(e)