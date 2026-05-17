import requests
import pandas as pd


OPEN_METEO_URL = (
    "https://api.open-meteo.com/v1/forecast?"
    "latitude=37.566&longitude=126.9784"
    "&daily=weather_code,temperature_2m_max,temperature_2m_min,"
    "wind_speed_10m_max,wind_gusts_10m_max,wind_direction_10m_dominant,"
    "precipitation_hours,precipitation_sum"
    "&hourly=temperature_2m,relative_humidity_2m,precipitation,"
    "weather_code,cloud_cover,wind_speed_10m,wind_direction_10m"
    "&current=temperature_2m,relative_humidity_2m,precipitation,"
    "weather_code,cloud_cover,pressure_msl,surface_pressure,"
    "wind_speed_10m,wind_direction_10m,wind_gusts_10m,"
    "apparent_temperature,rain"
    "&timezone=Asia%2FSeoul"
)


def get_current_weather() -> dict:
    response = requests.get(OPEN_METEO_URL, timeout=10)
    response.raise_for_status()
    data = response.json()
    return data["current"]


def get_hourly_weather() -> pd.DataFrame:
    response = requests.get(OPEN_METEO_URL, timeout=10)
    response.raise_for_status()
    data = response.json()
    hourly_df = pd.DataFrame(data["hourly"])
    return hourly_df


def get_daily_weather() -> pd.DataFrame:
    response = requests.get(OPEN_METEO_URL, timeout=10)
    response.raise_for_status()
    data = response.json()
    daily_df = pd.DataFrame(data["daily"])
    return daily_df