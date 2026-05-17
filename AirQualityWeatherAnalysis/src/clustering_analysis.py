"""K-Means clustering for city environmental type classification."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = PROJECT_ROOT / "output" / "reports"
CLUSTER_FEATURES = ["pm25", "pm10", "o3", "no2", "temperature", "humidity", "wind_speed", "risk_score"]

def run_kmeans_clustering(df: pd.DataFrame, n_clusters: int = 3) -> pd.DataFrame:
    features = [c for c in CLUSTER_FEATURES if c in df.columns]
    cluster_df = df.dropna(subset=features).copy()
    if len(cluster_df) < 2: raise ValueError("Not enough data for clustering.")
    n_clusters = min(n_clusters, len(cluster_df))
    X_scaled = StandardScaler().fit_transform(cluster_df[features])
    cluster_df["cluster"] = KMeans(n_clusters=n_clusters, random_state=42, n_init=10).fit_predict(X_scaled)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    cluster_df.to_csv(REPORT_DIR / "clustered_environment_data.csv", index=False, encoding="utf-8-sig")
    cluster_df.groupby("cluster")[features].mean().round(2).to_csv(REPORT_DIR / "cluster_summary.csv", encoding="utf-8-sig")
    return cluster_df

if __name__ == "__main__":
    from etl_pipeline import load_processed_current
    print(run_kmeans_clustering(load_processed_current())[["city", "risk_score", "cluster"]])
