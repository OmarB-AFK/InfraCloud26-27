# Add to this file for the Microweb app lab
from flask import Flask
from flask import request
from flask import render_template
import datetime
import requests

microweb_app = Flask(__name__)

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


# Makes datetime_now available in every template
@microweb_app.context_processor
def inject_now():
    return {"datetime_now": datetime.datetime.now()}


def describe(code):
    """Translate an Open-Meteo weather code into text."""
    if code == 0:
        return "Clear sky"
    if code <= 3:
        return "Partly cloudy"
    if code <= 48:
        return "Fog"
    if code <= 57:
        return "Drizzle"
    if code <= 67:
        return "Rain"
    if code <= 77:
        return "Snow"
    if code <= 82:
        return "Rain showers"
    if code <= 86:
        return "Snow showers"
    return "Thunderstorm"


def find_place(city, country=None):
    """Look up a city (optionally in a given country). Returns None if not found."""
    response = requests.get(
        GEOCODE_URL, params={"name": city, "count": 10}, timeout=10
    )
    results = response.json().get("results", [])

    if country:
        wanted = country.lower()
        for place in results:
            if (place.get("country", "").lower() == wanted
                    or place.get("country_code", "").lower() == wanted):
                return place
        return None
    return results[0] if results else None


def get_weather(lat, lon):
    response = requests.get(
        FORECAST_URL,
        params={
            "latitude": lat,
            "longitude": lon,
            "current_weather": "true",
            "daily": "precipitation_probability_max",
            "forecast_days": 1,
            "timezone": "auto",
        },
        timeout=10,
    )
    return response.json()


@microweb_app.route("/")
def main():
    return render_template("index.html")


@microweb_app.route("/map")
def map_page():
    return render_template("map.html")


@microweb_app.route("/weather", defaults={"city": "Gent", "country": "BE"})
@microweb_app.route("/weather/<city>", defaults={"country": None})
@microweb_app.route("/weather/<city>/<country>")
def weather_page(city, country):
    try:
        place = find_place(city, country)
        if place is None:
            label = city + (", " + country if country else "")
            return render_template("weather.html", error="City not found: " + label)

        data = get_weather(place["latitude"], place["longitude"])
    except requests.RequestException:
        return render_template("weather.html", error="Could not reach the weather service.")

    current = data["current_weather"]

    return render_template(
        "weather.html",
        error=None,
        place=place["name"] + ", " + place.get("country", ""),
        local_time=current["time"],
        temperature=current["temperature"],
        sky=describe(current["weathercode"]),
        wind=current["windspeed"],
        rain_chance=data["daily"]["precipitation_probability_max"][0],
    )


if __name__ == "__main__":
    microweb_app.run(host="127.0.0.1", port=5555)