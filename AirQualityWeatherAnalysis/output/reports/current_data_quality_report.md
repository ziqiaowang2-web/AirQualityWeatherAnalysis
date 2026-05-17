# Data Quality Report

## 1. Basic Dataset Information

- Total records: **7**
- Total columns: **40**
- Number of cities: **7**
- Duplicate records: **0**

## 2. Missing Values

| Column | Missing Count | Missing Rate (%) |
|---|---:|---:|
| air_time | 0 | 0.0 |
| aod | 0 | 0.0 |
| apparent_temperature | 0 | 0.0 |
| city | 0 | 0.0 |
| cloud_cover | 0 | 0.0 |
| co | 0 | 0.0 |
| dust | 0 | 0.0 |
| european_aqi | 0 | 0.0 |
| humidity | 0 | 0.0 |
| no2 | 0 | 0.0 |
| norm_cloud_cover | 0 | 0.0 |
| norm_co | 0 | 0.0 |
| norm_european_aqi | 0 | 0.0 |
| norm_humidity | 0 | 0.0 |
| norm_no2 | 0 | 0.0 |
| norm_o3 | 0 | 0.0 |
| norm_pm10 | 0 | 0.0 |
| norm_pm25 | 0 | 0.0 |
| norm_precipitation | 0 | 0.0 |
| norm_so2 | 0 | 0.0 |
| norm_temperature | 0 | 0.0 |
| norm_wind_speed | 0 | 0.0 |
| o3 | 0 | 0.0 |
| pm10 | 0 | 0.0 |
| pm25 | 0 | 0.0 |
| precipitation | 0 | 0.0 |
| pressure_msl | 0 | 0.0 |
| rain | 0 | 0.0 |
| risk_level | 0 | 0.0 |
| risk_score | 0 | 0.0 |
| so2 | 0 | 0.0 |
| surface_pressure | 0 | 0.0 |
| temperature | 0 | 0.0 |
| us_aqi | 0 | 0.0 |
| uv_index | 0 | 0.0 |
| weather_code | 0 | 0.0 |
| weather_time | 0 | 0.0 |
| wind_direction | 0 | 0.0 |
| wind_gusts | 0 | 0.0 |
| wind_speed | 0 | 0.0 |

## 3. Abnormal Value Checks

| Check Item | Count |
|---|---:|
| negative_pm25 | 0 |
| negative_pm10 | 0 |
| humidity_out_of_range | 0 |
| cloud_cover_out_of_range | 0 |

## 4. Data Types

| Column | Data Type |
|---|---|
| city | str |
| weather_time | datetime64[us] |
| temperature | float64 |
| humidity | float64 |
| precipitation | float64 |
| rain | float64 |
| weather_code | int64 |
| cloud_cover | float64 |
| pressure_msl | float64 |
| surface_pressure | float64 |
| wind_speed | float64 |
| wind_direction | int64 |
| wind_gusts | float64 |
| apparent_temperature | float64 |
| air_time | datetime64[us] |
| european_aqi | float64 |
| us_aqi | float64 |
| pm10 | float64 |
| pm25 | float64 |
| co | float64 |
| no2 | float64 |
| so2 | float64 |
| o3 | float64 |
| aod | float64 |
| dust | float64 |
| uv_index | float64 |
| norm_pm25 | float64 |
| norm_pm10 | float64 |
| norm_o3 | float64 |
| norm_no2 | float64 |
| norm_so2 | float64 |
| norm_co | float64 |
| norm_european_aqi | float64 |
| norm_temperature | float64 |
| norm_humidity | float64 |
| norm_wind_speed | float64 |
| norm_precipitation | float64 |
| norm_cloud_cover | float64 |
| risk_score | float64 |
| risk_level | str |

## 5. Interpretation

This report supports preprocessing and data quality management before EDA, modeling, and visualization.