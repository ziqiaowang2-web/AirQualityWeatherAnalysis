"""Random Forest model for risk level prediction and feature importance."""
from __future__ import annotations
from pathlib import Path
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = PROJECT_ROOT / "output" / "models"
REPORT_DIR = PROJECT_ROOT / "output" / "reports"
FEATURE_COLUMNS = ["pm25", "pm10", "o3", "no2", "so2", "co", "temperature", "humidity", "wind_speed", "precipitation", "cloud_cover"]

def train_risk_model(df: pd.DataFrame) -> dict:
    MODEL_DIR.mkdir(parents=True, exist_ok=True); REPORT_DIR.mkdir(parents=True, exist_ok=True)
    features = [c for c in FEATURE_COLUMNS if c in df.columns]
    model_df = df.dropna(subset=features + ["risk_level"]).copy()
    if len(model_df) < 20 or model_df["risk_level"].nunique() < 2:
        raise ValueError("Not enough data or class diversity. Use hourly ETL data.")
    X, y = model_df[features], model_df["risk_level"]
    stratify = y if y.value_counts().min() >= 2 else None
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=stratify)
    model = RandomForestClassifier(n_estimators=200, random_state=42, class_weight="balanced")
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    report_text = classification_report(y_test, y_pred, zero_division=0)
    model_path = MODEL_DIR / "risk_level_random_forest.pkl"
    joblib.dump(model, model_path)
    importance_df = pd.DataFrame({"feature": features, "importance": model.feature_importances_}).sort_values("importance", ascending=False)
    importance_path = REPORT_DIR / "feature_importance.csv"
    importance_df.to_csv(importance_path, index=False, encoding="utf-8-sig")
    report_path = REPORT_DIR / "model_report.md"
    report_path.write_text("# Risk Level Prediction Model Report\n\n" + f"## Accuracy\n\n**{accuracy:.4f}**\n\n" + "## Classification Report\n\n```text\n" + report_text + "\n```\n\n## Feature Importance\n\n" + importance_df.to_markdown(index=False), encoding="utf-8")
    return {"model": model, "model_path": model_path, "accuracy": accuracy, "classification_report": report_text, "feature_importance": importance_df, "report_path": report_path}

if __name__ == "__main__":
    from etl_pipeline import load_processed_hourly
    print(train_risk_model(load_processed_hourly())["accuracy"])
