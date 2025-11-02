import os
import requests
from django.conf import settings
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from apps.user.models import User
from apps.user.serializers import UserSerializer
from collections import OrderedDict
from datetime import datetime

OPENWEATHER_API_KEY = getattr(settings, "WEATHER_API_KEY", None) or os.getenv("WEATHER_API_KEY")
BASE_URL = "https://api.openweathermap.org/data/2.5"
GEOCODING_URL = "https://api.openweathermap.org/geo/1.0/direct"

# -----------------------------
# Mapa de iconos tipo emoji
# -----------------------------
ICON_MAP = {
    "Clear": "☀️",
    "Clouds": "☁️",
    "Few Clouds": "🌤️",
    "Scattered Clouds": "🌥️",
    "Broken Clouds": "☁️🌤️",
    "Shower Rain": "🌦️",
    "Rain": "🌧️",
    "Drizzle": "🌦️",
    "Thunderstorm": "⚡",
    "Snow": "❄️",
    "Mist": "🌫️",
    "Smoke": "💨",
    "Haze": "🌫️",
    "Dust": "🌪️",
    "Fog": "🌫️",
    "Sand": "🏜️",
    "Ash": "🌋",
    "Squall": "🌬️",
    "Tornado": "🌪️",
}

# -----------------------------
# Traducción días a español
# -----------------------------
DAYS_ES = {
    "Monday": "Lunes",
    "Tuesday": "Martes",
    "Wednesday": "Miércoles",
    "Thursday": "Jueves",
    "Friday": "Viernes",
    "Saturday": "Sábado",
    "Sunday": "Domingo",
}

# -----------------------------
# Endpoint de búsqueda de ciudad
# -----------------------------
@api_view(["GET"])
@permission_classes([AllowAny])
def search_city(request):
    q = request.query_params.get("q", "").strip()
    if not q:
        return Response({"results": []})

    if not OPENWEATHER_API_KEY:
        return Response({"results": [], "error": "API key no configurada"}, status=500)

    try:
        params = {"q": q, "limit": 30, "appid": OPENWEATHER_API_KEY}
        r = requests.get(GEOCODING_URL, params=params, timeout=8)
        r.raise_for_status()
        data = r.json()
        results = []

        for c in data:
            name = c.get("name")
            country = c.get("country")
            state = c.get("state")
            display = f"{name} ({country})" if not state else f"{name}, {state} ({country})"
            results.append({
                "name": name,
                "country": country,
                "state": state,
                "lat": c.get("lat"),
                "lon": c.get("lon"),
                "display": display
            })

        return Response({"results": results})

    except requests.RequestException as e:
        return Response({"results": [], "error": str(e)}, status=500)

# -----------------------------
# Endpoint de clima actual
# -----------------------------
@api_view(["GET"])
@permission_classes([AllowAny])
def get_weather(request):
    city = request.query_params.get("city")
    lat = request.query_params.get("lat")
    lon = request.query_params.get("lon")

    if not city and not (lat and lon):
        return Response({"error": "Falta 'city' o 'lat'+'lon'"}, status=400)

    if not OPENWEATHER_API_KEY:
        return Response({"error": "API key no configurada"}, status=500)

    try:
        params = {"appid": OPENWEATHER_API_KEY, "units": "metric", "lang": "es"}
        if city:
            params["q"] = city
        else:
            params["lat"] = lat
            params["lon"] = lon

        # Clima actual
        r_now = requests.get(f"{BASE_URL}/weather", params=params, timeout=10)
        now = r_now.json()
        if r_now.status_code != 200:
            return Response({"error": now.get("message", "Error consultando clima")}, status=400)

        # Pronóstico 5 días
        r_fore = requests.get(f"{BASE_URL}/forecast", params=params, timeout=10)
        forecast_json = r_fore.json()

        # Procesar pronóstico
        days = OrderedDict()
        for item in forecast_json.get("list", []):
            dt = datetime.fromtimestamp(item["dt"])
            day_en = dt.strftime("%A")
            day_es = DAYS_ES.get(day_en, day_en)
            weather_main = item["weather"][0]["main"]

            if day_es not in days:
                days[day_es] = {
                    "day": day_es,
                    "temp_min": item["main"]["temp_min"],
                    "temp_max": item["main"]["temp_max"],
                    "estado": item["weather"][0]["description"].capitalize(),
                    "icon": ICON_MAP.get(weather_main, "❔"),
                }
            else:
                days[day_es]["temp_min"] = min(days[day_es]["temp_min"], item["main"]["temp_min"])
                days[day_es]["temp_max"] = max(days[day_es]["temp_max"], item["main"]["temp_max"])

        # Limitar a 5 días
        forecast = []
        for i, (k, v) in enumerate(days.items()):
            if i >= 5:
                break
            v["temp_min"] = round(v["temp_min"])
            v["temp_max"] = round(v["temp_max"])
            forecast.append(v)

        # Resultado final
        data = {
            "city": now.get("name"),
            "temperature": round(now["main"]["temp"]),
            "temperature_min": round(now["main"].get("temp_min", now["main"]["temp"])),
            "weather_icon": ICON_MAP.get(now["weather"][0]["main"], "❔"),
            "description": now["weather"][0]["description"].capitalize(),
            "wind_speed": now.get("wind", {}).get("speed", 0),
            "humidity": now["main"].get("humidity", 0),
            "forecast": forecast,
        }

        return Response(data)

    except Exception as e:
        return Response({"error": str(e)}, status=500)

# -----------------------------
# Guardar ciudad del usuario
# -----------------------------
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def select_city(request):
    name = request.data.get("name")
    if not name:
        return Response({"error": "Campo 'name' requerido"}, status=400)

    user = request.user
    user.localidad = name
    user.save(update_fields=["localidad"])
    serializer = UserSerializer(user)
    return Response(serializer.data)

# -----------------------------
# Obtener la última ciudad del usuario
# -----------------------------
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_last_city(request):
    user = request.user
    return Response({"localidad": user.localidad or None})
