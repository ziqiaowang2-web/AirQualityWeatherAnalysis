"""Optimized Streamlit dashboard for the Open-Meteo air-quality/weather project.

Run from the project root:
    streamlit run src/openmeteo_dashboard.py

This file is designed to replace:
    E:\\PythonProject\\AirQualityWeatherAnalysis\\src\\openmeteo_dashboard.py
"""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from clustering_analysis import run_kmeans_clustering
from data_quality_report import build_quality_summary
from etl_pipeline import run_current_etl, run_hourly_etl
from model_training import train_risk_model
from statistical_analysis import wind_speed_pm25_analysis


st.set_page_config(
    page_title="Korea Air Quality & Weather Fusion Dashboard",
    page_icon="🌫️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# -----------------------------
# Page styling
# -----------------------------
st.markdown(
    """
    <style>
    .main-title {
        font-size: 2.35rem;
        font-weight: 800;
        margin-bottom: 0.1rem;
    }
    .sub-title {
        font-size: 1.02rem;
        color: #6b7280;
        margin-bottom: 1.2rem;
    }
    .kpi-card {
        background: linear-gradient(135deg, #f8fafc 0%, #eef2ff 100%);
        border: 1px solid #e5e7eb;
        border-radius: 18px;
        padding: 18px 18px;
        min-height: 112px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
    }
    .kpi-label {
        color: #64748b;
        font-size: 0.88rem;
        font-weight: 650;
        margin-bottom: 8px;
    }
    .kpi-value {
        color: #111827;
        font-size: 1.45rem;
        font-weight: 800;
        line-height: 1.2;
    }
    .kpi-note {
        color: #6b7280;
        font-size: 0.78rem;
        margin-top: 8px;
    }
    .section-card {
        border: 1px solid #e5e7eb;
        border-radius: 16px;
        padding: 18px 18px 10px 18px;
        margin: 10px 0 18px 0;
        background: #ffffff;
    }
    .risk-low {
        color: #047857;
        font-weight: 800;
    }
    .risk-medium {
        color: #b45309;
        font-weight: 800;
    }
    .risk-high {
        color: #b91c1c;
        font-weight: 800;
    }
    .small-muted {
        color: #6b7280;
        font-size: 0.9rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------
# Cached data loaders
# -----------------------------
@st.cache_data(ttl=600, show_spinner="실시간 도시 환경 데이터를 불러오는 중입니다...")
def load_current_data() -> pd.DataFrame:
    """Load current city-level weather and air-quality fusion data."""
    return run_current_etl()


@st.cache_data(ttl=1800, show_spinner="시간별 데이터를 불러오는 중입니다...")
def load_hourly_data() -> pd.DataFrame:
    """Load hourly data for model training and statistical analysis."""
    return run_hourly_etl()


# -----------------------------
# Utility helpers
# -----------------------------
def add_risk_badge(df: pd.DataFrame) -> pd.DataFrame:
    """Add an emoji risk label for clearer UI display."""
    result = df.copy()

    def badge(level: str) -> str:
        level = str(level).strip()
        if level.lower() == "low":
            return "🟢 Low"
        if level.lower() == "medium":
            return "🟡 Medium"
        if level.lower() == "high":
            return "🔴 High"
        return level

    if "risk_level" in result.columns:
        result["risk_badge"] = result["risk_level"].apply(badge)
    return result


def safe_mean(df: pd.DataFrame, col: str) -> float | None:
    if col not in df.columns or df[col].dropna().empty:
        return None
    return float(df[col].mean())


def safe_max_row(df: pd.DataFrame, col: str) -> pd.Series | None:
    if col not in df.columns or df[col].dropna().empty:
        return None
    return df.sort_values(col, ascending=False).iloc[0]


def format_number(value: float | None, suffix: str = "", digits: int = 2) -> str:
    if value is None or pd.isna(value):
        return "N/A"
    return f"{value:.{digits}f}{suffix}"


def render_kpi_card(label: str, value: str, note: str = "") -> None:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def draw_horizontal_bar_chart(
    df: pd.DataFrame,
    value_col: str,
    city_col: str = "city",
    title: str = "",
    x_title: str = "Value",
    height: int = 430,
) -> None:
    """Draw a horizontal bar chart so city names are readable."""
    if city_col not in df.columns or value_col not in df.columns:
        st.warning(f"'{city_col}' 또는 '{value_col}' 컬럼이 없어 차트를 표시할 수 없습니다.")
        return

    chart_df = df[[city_col, value_col]].dropna().copy()
    if chart_df.empty:
        st.warning(f"{value_col}에 대한 유효한 데이터가 없습니다.")
        return

    chart_df = chart_df.sort_values(value_col, ascending=True)

    fig = px.bar(
        chart_df,
        x=value_col,
        y=city_col,
        orientation="h",
        text=value_col,
        title=title,
    )
    fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    fig.update_layout(
        height=height,
        xaxis_title=x_title,
        yaxis_title="City",
        title_font_size=23,
        margin=dict(l=90, r=60, t=75, b=40),
    )
    st.plotly_chart(fig, use_container_width=True)


def draw_scatter_chart(df: pd.DataFrame, x_col: str, y_col: str, title: str) -> None:
    """Draw a Plotly scatter chart for weather-air-quality relationship analysis."""
    needed = ["city", x_col, y_col]
    if any(col not in df.columns for col in needed):
        st.warning("선택한 변수에 필요한 컬럼이 없습니다.")
        return

    chart_cols = needed + (["risk_score"] if "risk_score" in df.columns else [])
    chart_df = df[chart_cols].dropna().copy()
    if chart_df.empty:
        st.warning("선택한 산점도에 대한 유효한 데이터가 없습니다.")
        return

    fig = px.scatter(
        chart_df,
        x=x_col,
        y=y_col,
        color="city",
        size="risk_score" if "risk_score" in chart_df.columns else None,
        hover_name="city",
        title=title,
    )
    fig.update_layout(height=520, title_font_size=23)
    st.plotly_chart(fig, use_container_width=True)


def draw_correlation_heatmap(df: pd.DataFrame, columns: list[str]) -> None:
    """Draw a Plotly correlation heatmap."""
    valid_cols = [c for c in columns if c in df.columns]
    if len(valid_cols) < 2:
        st.warning("상관관계를 계산할 수 있는 컬럼이 부족합니다.")
        return

    corr = df[valid_cols].corr(numeric_only=True)
    fig = px.imshow(
        corr,
        text_auto=".2f",
        aspect="auto",
        title="Correlation Heatmap",
    )
    fig.update_layout(height=640, title_font_size=23)
    st.plotly_chart(fig, use_container_width=True)


def render_project_intro() -> None:
    st.markdown(
        """
        <div class="section-card">
        <b>Project Overview</b><br>
        본 시스템은 <b>Open-Meteo Weather API</b>와 <b>Open-Meteo Air Quality API</b>를 기반으로
        한국 주요 도시의 날씨 및 대기질 데이터를 실시간으로 수집하고, 데이터 융합, 품질 점검,
        위험 지수 계산, 예측 모델 및 군집 분석을 통해 도시 환경 위험도를 시각화하는 분석 시스템입니다.
        </div>
        """,
        unsafe_allow_html=True,
    )


# -----------------------------
# Header
# -----------------------------
st.markdown(
    '<div class="main-title">한국 주요 도시 대기질 및 날씨 융합 분석 시스템</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="sub-title">Korea Air Quality and Weather Fusion Analysis System based on Open-Meteo Multi-source APIs</div>',
    unsafe_allow_html=True,
)


try:
    current_df = add_risk_badge(load_current_data())

    # -----------------------------
    # Sidebar controls
    # -----------------------------
    with st.sidebar:
        st.header("⚙️ Dashboard Controls")
        st.caption("Open-Meteo API 기반 실시간 분석")

        all_cities = sorted(current_df["city"].dropna().unique().tolist()) if "city" in current_df.columns else []
        selected_cities = st.multiselect(
            "도시 선택",
            options=all_cities,
            default=all_cities,
        )

        metric_options = [
            c for c in ["risk_score", "pm25", "pm10", "european_aqi", "temperature", "humidity", "wind_speed"]
            if c in current_df.columns
        ]
        selected_metric = st.selectbox("핵심 비교 지표", metric_options, index=0 if metric_options else None)

        st.divider()
        if st.button("🔄 Refresh API Data", use_container_width=True):
            st.cache_data.clear()
            st.success("캐시를 삭제했습니다. 페이지를 새로고침하면 최신 데이터를 다시 불러옵니다.")

        st.download_button(
            label="⬇️ Download Current CSV",
            data=current_df.to_csv(index=False, encoding="utf-8-sig"),
            file_name="current_city_environment.csv",
            mime="text/csv",
            use_container_width=True,
        )

        st.divider()
        st.markdown("**Data Sources**")
        st.caption("Weather API: Open-Meteo Forecast API")
        st.caption("Air Quality API: Open-Meteo Air Quality API")
        st.caption("Update cache: 10 minutes")

    filtered_df = current_df[current_df["city"].isin(selected_cities)].copy() if selected_cities else current_df.copy()

    if filtered_df.empty:
        st.warning("선택된 도시 데이터가 없습니다. 왼쪽 사이드바에서 도시를 선택해 주세요.")
        st.stop()

    # -----------------------------
    # KPI cards
    # -----------------------------
    highest_risk = safe_max_row(filtered_df, "risk_score")
    highest_aqi = safe_max_row(filtered_df, "european_aqi")
    avg_pm25 = safe_mean(filtered_df, "pm25")
    avg_pm10 = safe_mean(filtered_df, "pm10")

    update_time = "N/A"
    for time_col in ["air_time", "weather_time"]:
        if time_col in filtered_df.columns and not filtered_df[time_col].dropna().empty:
            update_time = str(filtered_df[time_col].dropna().iloc[0])
            break

    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        render_kpi_card(
            "Highest Risk City",
            f"{highest_risk['city']}" if highest_risk is not None else "N/A",
            f"Risk Score {highest_risk['risk_score']:.2f}" if highest_risk is not None else "",
        )
    with k2:
        render_kpi_card("Average PM2.5", format_number(avg_pm25), "μg/m³")
    with k3:
        render_kpi_card("Average PM10", format_number(avg_pm10), "μg/m³")
    with k4:
        render_kpi_card(
            "Highest AQI",
            f"{highest_aqi['city']}" if highest_aqi is not None else "N/A",
            f"European AQI {highest_aqi['european_aqi']:.2f}" if highest_aqi is not None else "",
        )
    with k5:
        render_kpi_card("Data Time", update_time, "API returned time")

    render_project_intro()

    # -----------------------------
    # Tabs
    # -----------------------------
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
        [
            "📌 Overview",
            "🌫️ Air Quality",
            "🌦️ Weather Impact",
            "🧹 Data Quality",
            "🤖 Model & Features",
            "🧩 Clustering & Statistics",
        ]
    )

    with tab1:
        st.subheader("실시간 도시 환경 데이터")
        overview_cols = [
            "city", "weather_time", "air_time", "temperature", "humidity", "wind_speed",
            "precipitation", "pm25", "pm10", "european_aqi", "risk_score", "risk_badge",
        ]
        existing_cols = [c for c in overview_cols if c in filtered_df.columns]
        st.dataframe(filtered_df[existing_cols], use_container_width=True, hide_index=True)

        left, right = st.columns([1.1, 1])
        with left:
            if selected_metric:
                draw_horizontal_bar_chart(
                    filtered_df,
                    value_col=selected_metric,
                    title=f"도시별 {selected_metric} 비교",
                    x_title=selected_metric,
                )
        with right:
            if "risk_level" in filtered_df.columns:
                grade_count = filtered_df["risk_badge"].value_counts().reset_index()
                grade_count.columns = ["risk_level", "count"]
                fig = px.pie(
                    grade_count,
                    values="count",
                    names="risk_level",
                    title="Risk Level Distribution",
                    hole=0.42,
                )
                fig.update_layout(height=430, title_font_size=23)
                st.plotly_chart(fig, use_container_width=True)

        if highest_risk is not None:
            st.warning(
                f"현재 선택된 도시 중 환경 위험도가 가장 높은 도시는 **{highest_risk['city']}**입니다. "
                f"Risk Score는 **{highest_risk['risk_score']:.2f}**입니다."
            )

    with tab2:
        st.subheader("대기질 지표 도시별 비교")
        c1, c2 = st.columns(2)
        with c1:
            draw_horizontal_bar_chart(filtered_df, "pm25", title="도시별 PM2.5 비교", x_title="PM2.5")
        with c2:
            draw_horizontal_bar_chart(filtered_df, "pm10", title="도시별 PM10 비교", x_title="PM10")

        c3, c4 = st.columns(2)
        with c3:
            draw_horizontal_bar_chart(filtered_df, "european_aqi", title="도시별 European AQI 비교", x_title="European AQI")
        with c4:
            if "us_aqi" in filtered_df.columns:
                draw_horizontal_bar_chart(filtered_df, "us_aqi", title="도시별 US AQI 비교", x_title="US AQI")
            else:
                draw_horizontal_bar_chart(filtered_df, "o3", title="도시별 O3 비교", x_title="O3")

        st.subheader("대기질 상세 데이터")
        air_cols = ["city", "pm25", "pm10", "o3", "no2", "so2", "co", "european_aqi", "us_aqi", "risk_score", "risk_badge"]
        air_cols = [c for c in air_cols if c in filtered_df.columns]
        st.dataframe(filtered_df[air_cols], use_container_width=True, hide_index=True)

    with tab3:
        st.subheader("날씨 요인과 대기질 관계")
        weather_variables = [c for c in ["wind_speed", "humidity", "temperature", "precipitation", "cloud_cover"] if c in filtered_df.columns]
        air_variables = [c for c in ["pm25", "pm10", "o3", "no2", "european_aqi", "risk_score"] if c in filtered_df.columns]

        col_a, col_b = st.columns(2)
        with col_a:
            x_axis = st.selectbox("Weather variable", weather_variables, index=0 if weather_variables else None)
        with col_b:
            y_axis = st.selectbox("Air quality variable", air_variables, index=0 if air_variables else None)

        if x_axis and y_axis:
            draw_scatter_chart(filtered_df, x_col=x_axis, y_col=y_axis, title=f"{x_axis} vs {y_axis}")

        st.subheader("상관관계 분석")
        corr_cols = [
            "temperature", "humidity", "wind_speed", "precipitation", "cloud_cover",
            "pm25", "pm10", "o3", "no2", "so2", "co", "european_aqi", "risk_score",
        ]
        corr_cols = [c for c in corr_cols if c in filtered_df.columns]
        draw_correlation_heatmap(filtered_df, corr_cols)
        with st.expander("Correlation Matrix Table"):
            st.dataframe(filtered_df[corr_cols].corr(numeric_only=True), use_container_width=True)

    with tab4:
        st.subheader("데이터 품질 보고서")
        summary = build_quality_summary(filtered_df)
        q1, q2, q3, q4 = st.columns(4)
        q1.metric("Rows", summary.get("total_rows", 0))
        q2.metric("Columns", summary.get("total_columns", 0))
        q3.metric("Cities", summary.get("city_count", 0))
        q4.metric("Duplicates", summary.get("duplicate_count", 0))

        missing_counts = summary.get("missing_counts", {})
        missing_rates = summary.get("missing_rates", {})
        missing_df = pd.DataFrame(
            {
                "column": list(missing_counts.keys()),
                "missing_count": list(missing_counts.values()),
                "missing_rate": [missing_rates.get(c, 0) for c in missing_counts.keys()],
            }
        ).sort_values("missing_rate", ascending=False)

        st.markdown("#### Missing Value Summary")
        st.dataframe(missing_df, use_container_width=True, hide_index=True)

        st.markdown("#### Abnormal Value Checks")
        st.json(summary.get("abnormal_checks", {}))

        st.info(
            "이 탭은 데이터 전처리 및 데이터 품질 관리 단계에 해당합니다. "
            "결측치, 중복값, 이상값을 확인하여 분석 결과의 신뢰성을 높입니다."
        )

    with tab5:
        st.subheader("Random Forest 위험 등급 예측 및 특성 중요도")
        st.caption("시간별 데이터를 수집하여 위험 등급 예측 모델을 학습합니다. API 요청 시간이 조금 걸릴 수 있습니다.")

        if st.button("Run hourly ETL and train model", use_container_width=True):
            result = train_risk_model(load_hourly_data())
            st.success(f"Model training completed. Accuracy: {result['accuracy']:.4f}")
            st.text(result["classification_report"])

            feature_importance = result["feature_importance"]
            st.dataframe(feature_importance, use_container_width=True, hide_index=True)

            if "feature" in feature_importance.columns and "importance" in feature_importance.columns:
                fi_chart = feature_importance.rename(columns={"feature": "feature_name"})
                draw_horizontal_bar_chart(
                    fi_chart,
                    value_col="importance",
                    city_col="feature_name",
                    title="Feature Importance",
                    x_title="Importance",
                    height=520,
                )
        else:
            st.info("버튼을 클릭하면 시간별 데이터를 기반으로 모델을 학습합니다.")

        st.markdown(
            """
            <div class="section-card">
            <b>분석 의미</b><br>
            특성 중요도는 어떤 변수가 환경 위험 등급 예측에 더 큰 영향을 주는지 보여줍니다.
            이는 데이터 축소 및 특성 선택 개념과 연결됩니다.
            </div>
            """,
            unsafe_allow_html=True,
        )

    with tab6:
        st.subheader("K-Means 도시 환경 유형 분류")
        try:
            clustered = run_kmeans_clustering(filtered_df)
            if "risk_badge" not in clustered.columns and "risk_level" in clustered.columns:
                clustered = add_risk_badge(clustered)

            cluster_cols = ["city", "risk_score", "risk_badge", "pm25", "pm10", "wind_speed", "cluster"]
            cluster_cols = [c for c in cluster_cols if c in clustered.columns]
            st.dataframe(clustered[cluster_cols], use_container_width=True, hide_index=True)

            if "cluster" in clustered.columns and "pm25" in clustered.columns and "risk_score" in clustered.columns:
                fig = px.scatter(
                    clustered,
                    x="pm25",
                    y="risk_score",
                    color="cluster",
                    hover_name="city",
                    size="pm10" if "pm10" in clustered.columns else None,
                    title="City Clustering by Environmental Features",
                )
                fig.update_layout(height=520, title_font_size=23)
                st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.warning(f"Clustering could not be completed: {e}")

        st.subheader("풍속과 PM2.5 통계 분석")
        st.caption("풍속이 높은 조건과 낮은 조건에서 PM2.5 평균값 차이를 비교합니다.")
        if st.button("Run statistical analysis with hourly data", use_container_width=True):
            stat_result = wind_speed_pm25_analysis(load_hourly_data())
            st.dataframe(stat_result["group_stats"], use_container_width=True)
            if stat_result.get("p_value") is not None:
                st.write(f"p-value: **{stat_result['p_value']:.5f}**")
        else:
            st.info("버튼을 클릭하면 시간별 데이터를 기반으로 통계 분석을 수행합니다.")

except Exception as e:
    st.error("데이터를 불러오는 중 오류가 발생했습니다.")
    st.exception(e)
