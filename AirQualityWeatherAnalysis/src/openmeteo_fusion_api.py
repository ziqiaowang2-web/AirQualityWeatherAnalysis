"""
Open-Meteo multi-source API module.
Collects weather data and air quality data without API keys.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List
import pandas as pd
import requests

@dataclass(frozen=True)
class City:
    name: str
    latitude: float
    longitude: float

CITIES: Dict[str, City] = {
    "Seoul": City("Seoul", 37.5660, 126.9784),
    "Busan": City("Busan", 35.1796, 129.0756),
    "Incheon": City("Incheon", 37.4563, 126.7052),
    "Daegu": City("Daegu", 35.8714, 128.6014),
    "Daejeon": City("Daejeon", 36.3504, 127.3845),
    "Gwangju": City("Gwangju", 35.1595, 126.8526),
    "Jeju": City("Jeju", 33.4996, 126.5312),
}

WEATHER_CURRENT_VARS = [
    "temperature_2m", "relative_humidity_2m", "precipitation",
    "weather_code", "cloud_cover", "pressure_msl", "surface_pressure",
    "wind_speed_10m", "wind_direction_10m", "wind_gusts_10m",
    "apparent_temperature", "rain",
]
WEATHER_HOURLY_VARS = [
    "temperature_2m", "relative_humidity_2m", "precipitation",
    "weather_code", "cloud_cover", "wind_speed_10m", "wind_direction_10m",
]
AIR_CURRENT_VARS = [
    "european_aqi", "us_aqi", "pm10", "pm2_5", "carbon_monoxide",
    "nitrogen_dioxide", "sulphur_dioxide", "ozone",
    "aerosol_optical_depth", "dust", "uv_index",
]
AIR_HOURLY_VARS = AIR_CURRENT_VARS.copy()

def _get_json(url: str) -> dict:
    response = requests.get(url, timeout=20)
    response.raise_for_status()
    return response.json()

def _weather_url(city: City, mode: str = "current") -> str:
    if mode == "current":
        variables = ",".join(WEATHER_CURRENT_VARS)
        return ("https://api.open-meteo.com/v1/forecast?"
                f"latitude={city.latitude}&longitude={city.longitude}"
                f"&current={variables}&timezone=Asia%2FSeoul")
    variables = ",".join(WEATHER_HOURLY_VARS)
    return ("https://api.open-meteo.com/v1/forecast?"
            f"latitude={city.latitude}&longitude={city.longitude}"
            f"&hourly={variables}&timezone=Asia%2FSeoul")

def _air_url(city: City, mode: str = "current") -> str:
    if mode == "current":
        variables = ",".join(AIR_CURRENT_VARS)
        return ("https://air-quality-api.open-meteo.com/v1/air-quality?"
                f"latitude={city.latitude}&longitude={city.longitude}"
                f"&current={variables}&timezone=Asia%2FSeoul")
    variables = ",".join(AIR_HOURLY_VARS)
    return ("https://air-quality-api.open-meteo.com/v1/air-quality?"
            f"latitude={city.latitude}&longitude={city.longitude}"
            f"&hourly={variables}&timezone=Asia%2FSeoul")

def get_current_weather(city: City) -> dict:
    current = _get_json(_weather_url(city, "current")).get("current", {})
    return {
        "city": city.name,
        "weather_time": current.get("time"),
        "temperature": current.get("temperature_2m"),
        "humidity": current.get("relative_humidity_2m"),
        "precipitation": current.get("precipitation"),
        "rain": current.get("rain"),
        "weather_code": current.get("weather_code"),
        "cloud_cover": current.get("cloud_cover"),
        "pressure_msl": current.get("pressure_msl"),
        "surface_pressure": current.get("surface_pressure"),
        "wind_speed": current.get("wind_speed_10m"),
        "wind_direction": current.get("wind_direction_10m"),
        "wind_gusts": current.get("wind_gusts_10m"),
        "apparent_temperature": current.get("apparent_temperature"),
    }

def get_current_air_quality(city: City) -> dict:
    current = _get_json(_air_url(city, "current")).get("current", {})
    return {
        "city": city.name,
        "air_time": current.get("time"),
        "european_aqi": current.get("european_aqi"),
        "us_aqi": current.get("us_aqi"),
        "pm10": current.get("pm10"),
        "pm25": current.get("pm2_5"),
        "co": current.get("carbon_monoxide"),
        "no2": current.get("nitrogen_dioxide"),
        "so2": current.get("sulphur_dioxide"),
        "o3": current.get("ozone"),
        "aod": current.get("aerosol_optical_depth"),
        "dust": current.get("dust"),
        "uv_index": current.get("uv_index"),
    }

def get_current_city_environment_data(city_names: List[str] | None = None) -> pd.DataFrame:
    selected = city_names or list(CITIES.keys())
    records = []
    for city_name in selected:
        city = CITIES[city_name]
        records.append({**get_current_weather(city), **get_current_air_quality(city)})
    return pd.DataFrame(records)

def get_hourly_weather(city: City) -> pd.DataFrame:
    data = _get_json(_weather_url(city, "hourly"))
    df = pd.DataFrame(data.get("hourly", {}))
    df.insert(0, "city", city.name)
    return df.rename(columns={
        "temperature_2m": "temperature",
        "relative_humidity_2m": "humidity",
        "wind_speed_10m": "wind_speed",
        "wind_direction_10m": "wind_direction",
    })

def get_hourly_air_quality(city: City) -> pd.DataFrame:
    data = _get_json(_air_url(city, "hourly"))
    df = pd.DataFrame(data.get("hourly", {}))
    df.insert(0, "city", city.name)
    return df.rename(columns={
        "pm2_5": "pm25",
        "carbon_monoxide": "co",
        "nitrogen_dioxide": "no2",
        "sulphur_dioxide": "so2",
        "ozone": "o3",
        "aerosol_optical_depth": "aod",
    })

def get_hourly_city_environment_data(city_names: List[str] | None = None) -> pd.DataFrame:
    selected = city_names or list(CITIES.keys())
    frames = []
    for city_name in selected:
        city = CITIES[city_name]
        weather_df = get_hourly_weather(city)
        air_df = get_hourly_air_quality(city)
        frames.append(pd.merge(weather_df, air_df, on=["city", "time"], how="inner"))
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()

if __name__ == "__main__":
    print(get_current_city_environment_data())
    print(get_hourly_city_environment_data().head())
