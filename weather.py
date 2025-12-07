import requests
from geopy.geocoders import Nominatim
from datetime import datetime, timedelta
import os

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

def get_weather(city_name: str):
    # 地域名を自動で英語に変換
    geolocator = Nominatim(user_agent="weather_bot")
    location = geolocator.geocode(city_name)
    if not location:
        return f"{city_name} の位置情報が見つかりませんでした。"

    lat, lon = location.latitude, location.longitude

    # 5 Day / 3 Hour Forecast API
    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "lat": lat,
        "lon": lon,
        "units": "metric",
        "appid": OPENWEATHER_API_KEY
    }

    res = requests.get(url, params=params)
    if res.status_code != 200:
        return f"天気情報の取得に失敗しました。ステータスコード: {res.status_code}"

    data = res.json()
    now = datetime.utcnow()
    today = now.date()
    tomorrow = today + timedelta(days=1)

    # 今日・明日のデータ抽出
    weather_msg = f"{city_name} の天気情報:\n"
    for day_label, day_date in [("今日", today), ("明日", tomorrow)]:
        day_data = [d for d in data["list"] if datetime.utcfromtimestamp(d["dt"]).date() == day_date]
        if not day_data:
            weather_msg += f"{day_label}のデータはありません。\n"
            continue

        temps = [d["main"]["temp"] for d in day_data]
        temp_max = max(temps)
        temp_min = min(temps)
        weather_msg += f"{day_label}の最高気温: {temp_max}°C, 最低気温: {temp_min}°C\n"

        weather_msg += "3時間ごとの降水確率:\n"
        for d in day_data:
            hour = datetime.utcfromtimestamp(d["dt"]).hour
            pop = d.get("pop", 0) * 100
            weather_msg += f"{hour}時: {pop:.0f}%\n"
        weather_msg += "\n"

    return weather_msg
