import requests
import streamlit as st
from datetime import datetime

st.set_page_config(
    page_title="WeatherNow | Live Weather",
    page_icon="🌤️",
    layout="centered",
)

st.markdown("""
<style>
.stApp {
    background: radial-gradient(circle at top left, #183b50 0, #0b1724 42%, #07111b 100%);
    color: #f4f7fb;
}
.block-container { max-width: 850px; padding-top: 2.5rem; }
h1, h2, h3, p, label { color: #f4f7fb !important; }
.hero {
    padding: 1.8rem 1.6rem;
    border: 1px solid rgba(255,255,255,.13);
    border-radius: 24px;
    background: linear-gradient(135deg, rgba(22,68,88,.88), rgba(16,30,49,.88));
    box-shadow: 0 18px 50px rgba(0,0,0,.22);
    margin-bottom: 1.2rem;
}
.muted { color: #b8c8d8 !important; }
.weather-card {
    padding: 1.4rem;
    border-radius: 20px;
    background: rgba(255,255,255,.08);
    border: 1px solid rgba(255,255,255,.12);
    text-align: center;
}
.metric {
    padding: 1rem .5rem;
    border-radius: 16px;
    background: rgba(255,255,255,.07);
    border: 1px solid rgba(255,255,255,.10);
}
div.stButton > button {
    border-radius: 12px;
    border: 0;
    background: #49d6a0;
    color: #07111b;
    font-weight: 700;
    min-height: 2.8rem;
}
div.stButton > button:hover { background: #75e7b8; color: #07111b; }
</style>
""", unsafe_allow_html=True)

WEATHER_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Rime fog", 51: "Light drizzle", 53: "Drizzle",
    55: "Dense drizzle", 56: "Freezing drizzle", 57: "Heavy freezing drizzle",
    61: "Light rain", 63: "Rain", 65: "Heavy rain", 66: "Freezing rain",
    67: "Heavy freezing rain", 71: "Light snow", 73: "Snow", 75: "Heavy snow",
    77: "Snow grains", 80: "Rain showers", 81: "Rain showers", 82: "Heavy showers",
    85: "Snow showers", 86: "Heavy snow showers", 95: "Thunderstorm",
    96: "Thunderstorm with hail", 99: "Thunderstorm with heavy hail"
}

def get_weather(city):
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"
    geo_response = requests.get(
        geo_url, params={"name": city, "count": 1, "language": "en", "format": "json"},
        timeout=15
    )
    geo_response.raise_for_status()
    places = geo_response.json().get("results", [])
    if not places:
        return None, None

    place = places[0]
    weather_url = "https://api.open-meteo.com/v1/forecast"
    weather_response = requests.get(
        weather_url,
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
            "timezone": "auto",
        },
        timeout=15,
    )
    weather_response.raise_for_status()
    return place, weather_response.json()["current"]

st.markdown("""
<div class="hero">
    <p class="muted">YOUR PERSONAL WEATHER DASHBOARD</p>
    <h1 style="font-size:2.6rem; margin-bottom:.2rem;">🌤️ WeatherNow</h1>
    <p class="muted">A simple, live look at the weather anywhere in the world.</p>
</div>
""", unsafe_allow_html=True)

st.subheader("Check your city's weather")
city = st.text_input("Enter a city", placeholder="For example: Pune, Mumbai, London")
search = st.button("Get weather", use_container_width=True)

if search:
    if not city.strip():
        st.warning("Please enter a city name first.")
    else:
        try:
            with st.spinner("Getting the latest weather..."):
                place, current = get_weather(city.strip())
            if place is None:
                st.error("City not found. Check the spelling and try again.")
            else:
                name = place.get("name", city.title())
                country = place.get("country", "")
                description = WEATHER_CODES.get(current.get("weather_code"), "Current conditions")
                temp = current.get("temperature_2m", "—")
                humidity = current.get("relative_humidity_2m", "—")
                wind = current.get("wind_speed_10m", "—")
                observed = current.get("time", "")
                st.markdown(f"""
                <div class="weather-card">
                    <div class="muted">CURRENT WEATHER IN</div>
                    <h2 style="margin:.35rem 0;">{name}, {country}</h2>
                    <div style="font-size:4.2rem; font-weight:750; line-height:1.2;">{temp}°C</div>
                    <div style="font-size:1.2rem;">{description}</div>
                    <p class="muted" style="margin-top:.8rem;">Local observation time: {observed}</p>
                </div>
                """, unsafe_allow_html=True)

                st.write("")
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown(f'<div class="metric"><div class="muted">💧 Humidity</div><h2>{humidity}%</h2></div>', unsafe_allow_html=True)
                with c2:
                    st.markdown(f'<div class="metric"><div class="muted">💨 Wind speed</div><h2>{wind} km/h</h2></div>', unsafe_allow_html=True)
        except requests.RequestException:
            st.error("Could not reach the weather service. Please check your internet connection and try again.")

st.markdown("---")
st.markdown('<p class="muted" style="text-align:center;">Built with Python · Weather data by Open-Meteo · Free to use</p>', unsafe_allow_html=True)
