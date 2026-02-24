import requests
from datetime import datetime
from typing import Optional


class WeatherAPI:
    def __init__(self, api_key: str):
        self.api_key = api_key or ""
        self.base_url = "https://api.openweathermap.org/data/2.5"
    
    def get_current_weather(self, city: str) -> Optional[dict]:
        url = f"{self.base_url}/weather"
        params = {
            "q": city,
            "appid": self.api_key,
            "units": "metric"
        }
        try:
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                return {
                    "city": data["name"],
                    "country": data["sys"]["country"],
                    "temp": round(data["main"]["temp"]),
                    "feels_like": round(data["main"]["feels_like"]),
                    "humidity": data["main"]["humidity"],
                    "description": data["weather"][0]["description"].capitalize(),
                    "icon": data["weather"][0]["icon"]
                }
        except Exception:
            pass
        return None
    
    def get_forecast(self, city: str, days: int = 2) -> Optional[list]:
        url = f"{self.base_url}/forecast"
        params = {
            "q": city,
            "appid": self.api_key,
            "units": "metric",
            "cnt": days * 8
        }
        try:
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                forecasts = []
                for item in data["list"]:
                    forecasts.append({
                        "datetime": datetime.fromtimestamp(item["dt"]),
                        "temp": round(item["main"]["temp"]),
                        "description": item["weather"][0]["description"].capitalize(),
                        "icon": item["weather"][0]["icon"]
                    })
                return forecasts
        except Exception:
            pass
        return None
    
    def format_weather_message(self, city: str, is_today: bool = True) -> str:
        if is_today:
            weather = self.get_current_weather(city)
            if weather:
                return (
                    f"🌤️ Today's Weather in {weather['city']}, {weather['country']}:\n"
                    f"Temperature: {weather['temp']}°C (feels like {weather['feels_like']}°C)\n"
                    f"Humidity: {weather['humidity']}%\n"
                    f"Condition: {weather['description']}"
                )
        else:
            forecast = self.get_forecast(city, days=2)
            if forecast and len(forecast) >= 2:
                day2 = forecast[len(forecast)//2]
                return (
                    f"🌤️ Tomorrow's Weather in {city}:\n"
                    f"Temperature: {day2['temp']}°C\n"
                    f"Condition: {day2['description']}"
                )
        return f"Unable to fetch weather data for {city}"
