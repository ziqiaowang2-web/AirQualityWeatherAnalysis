from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
RAW_AIR_PATH = DATA_DIR / "raw" / "air" / "seoul_air_quality_sample.csv"
RAW_WEATHER_PATH = DATA_DIR / "raw" / "weather" / "seoul_weather_sample.csv"
PROCESSED_PATH = DATA_DIR / "processed" / "seoul_air_weather_merged.csv"
FIGURE_DIR = BASE_DIR / "output" / "figures"
MODEL_DIR = BASE_DIR / "output" / "models"
REPORT_DIR = BASE_DIR / "output" / "reports"

for path in [FIGURE_DIR, MODEL_DIR, REPORT_DIR, PROCESSED_PATH.parent]:
    path.mkdir(parents=True, exist_ok=True)
