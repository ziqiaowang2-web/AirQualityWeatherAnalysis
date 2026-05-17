import pandas as pd

def read_csv_safely(path):
    """韩国 CSV 有时是 utf-8，有时是 cp949。这里自动尝试。"""
    encodings = ["utf-8-sig", "utf-8", "cp949", "euc-kr"]
    last_error = None
    for enc in encodings:
        try:
            return pd.read_csv(path, encoding=enc)
        except Exception as e:
            last_error = e
    raise last_error

def load_air_data(path):
    df = read_csv_safely(path)
    print("[1] Air quality data loaded:", df.shape)
    return df

def load_weather_data(path):
    df = read_csv_safely(path)
    print("[2] Weather data loaded:", df.shape)
    return df
