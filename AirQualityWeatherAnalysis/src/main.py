"""Full pipeline. Run from project root: python src/main.py"""
from __future__ import annotations
from clustering_analysis import run_kmeans_clustering
from eda_analysis import run_eda
from etl_pipeline import run_current_etl, run_hourly_etl
from model_training import train_risk_model
from statistical_analysis import wind_speed_pm25_analysis

def main():
    print("1. Running current ETL...")
    current_df = run_current_etl(); print(current_df.head())
    print("\n2. Running EDA on current data...")
    for path in run_eda(current_df): print(f"Generated figure: {path}")
    print("\n3. Running clustering on current data...")
    print(run_kmeans_clustering(current_df)[["city", "risk_score", "risk_level", "cluster"]])
    print("\n4. Running hourly ETL for model and statistical analysis...")
    hourly_df = run_hourly_etl(); print(hourly_df.head())
    print("\n5. Training risk prediction model...")
    model_result = train_risk_model(hourly_df)
    print("Model accuracy:", model_result["accuracy"])
    print("Model report:", model_result["report_path"])
    print("\n6. Running statistical analysis...")
    stat_result = wind_speed_pm25_analysis(hourly_df)
    print(stat_result["group_stats"]); print("Statistical report:", stat_result["report_path"])
    print("\nProject pipeline completed successfully.")

if __name__ == "__main__": main()
