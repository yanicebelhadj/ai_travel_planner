import os
import requests
from typing import Any, Dict, Optional
from crewai_tools import BaseTool


class OpenWeatherMapTool(BaseTool):
    """
    Tool OpenWeatherMap (Current weather + forecast via One Call 3.0 si dispo).
    Entrée simple: une ville + optional country code.
    """

    name: str = "openweathermap_weather"
    description: str = (
        "Get current weather and basic forecast for a given city using OpenWeatherMap. "
        "Input JSON: { 'city': 'Paris', 'country': 'FR' (optional), 'units': 'metric'|'imperial' (optional) }"
    )

    def _run(self, city: str, country: Optional[str] = None, units: str = "metric") -> Dict[str, Any]:
        api_key = os.getenv("OPENWEATHERMAP_API_KEY")
        if not api_key:
            raise ValueError("OPENWEATHERMAP_API_KEY manquante dans .env")

        q = f"{city},{country}" if country else city

        # 1) Current weather (pour avoir lat/lon)
        geo_url = "https://api.openweathermap.org/data/2.5/weather"
        r = requests.get(
            geo_url,
            params={"q": q, "appid": api_key, "units": units},
            timeout=20,
        )
        r.raise_for_status()
        current = r.json()

        lat = current["coord"]["lat"]
        lon = current["coord"]["lon"]

        # 2) Forecast (One Call 3.0 si ton plan l'autorise, sinon fallback 5-day)
        onecall_url = "https://api.openweathermap.org/data/3.0/onecall"
        forecast_data = None
        try:
            r2 = requests.get(
                onecall_url,
                params={
                    "lat": lat,
                    "lon": lon,
                    "appid": api_key,
                    "units": units,
                    "exclude": "minutely,alerts",
                },
                timeout=20,
            )
            # si 401/403 selon plan -> on tombe en fallback
            if r2.status_code == 200:
                forecast_data = r2.json()
            else:
                forecast_data = None
        except Exception:
            forecast_data = None

        if forecast_data is None:
            # fallback: forecast 5 jours / 3h
            f_url = "https://api.openweathermap.org/data/2.5/forecast"
            r3 = requests.get(
                f_url,
                params={"q": q, "appid": api_key, "units": units},
                timeout=20,
            )
            r3.raise_for_status()
            forecast_data = r3.json()

        # réponse normalisée
        out = {
            "query": {"city": city, "country": country, "units": units},
            "current": {
                "temp": current.get("main", {}).get("temp"),
                "feels_like": current.get("main", {}).get("feels_like"),
                "humidity": current.get("main", {}).get("humidity"),
                "wind_speed": current.get("wind", {}).get("speed"),
                "weather": (current.get("weather") or [{}])[0].get("description"),
                "clouds": current.get("clouds", {}).get("all"),
            },
            "location": {
                "name": current.get("name"),
                "lat": lat,
                "lon": lon,
                "country": current.get("sys", {}).get("country"),
            },
            "forecast_raw": forecast_data,
        }
        return out
