
import streamlit as st
import requests
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="WeatherNow 3.0",
    page_icon="🟢",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: radial-gradient(circle at top, #10251a, #050807 65%);
    color: #eafff1;
}
.block-container {
    max-width: 1200px;
    padding-top: 2rem;
}
h1, h2, h3, p, label {
    color: #eafff1 !important;
}
.hero {
    padding: 35px;
    border-radius: 24px;
    background: linear-gradient(120deg, #10251a, #08110c);
    border: 1px solid #28d878;
    box-shadow: 0 0 30px rgba(40,216,120,.12);
}
.green { color: #39ff88 !important; }
.card {
    padding: 22px;
    border-radius: 18px;
    text-align: center;
    background: rgba(30,70,45,.24);
    border: 1px solid rgba(57,255,136,.22);
    margin-bottom: 12px;
}
.temperature {
    font-size: 65px;
    font-weight: 800;
    color: #39ff88;
}
.day-card {
    padding: 13px 5px;
    border-radius: 14px;
    background: #102019;
    border: 1px solid #205c38;
    text-align: center;
}
.stButton button {
    background: #39ff88;
    color: #041008;
    border: none;
    border-radius: 12px;
    font-weight: 800;
    min-height: 42px;
}
.stButton button:hover {
    background: #9affbd;
    color: #041008;
}
div[data-testid="stMetric"] {
    background: #102019;
    border: 1px solid #205c38;
    padding: 15px;
    border-radius: 14px;
}
</style>
""", unsafe_allow_html=True)

WEATHER = {
    0: ("☀️", "Clear sky"),
    1: ("🌤️", "Mainly clear"),
    2: ("⛅", "Partly cloudy"),
    3: ("☁️", "Overcast"),
    45: ("🌫️", "Fog"),
    48: ("🌫️", "Rime fog"),
    51: ("🌦️", "Light drizzle"),
    53: ("🌦️", "Drizzle"),
    55: ("🌧️", "Heavy drizzle"),
    61: ("🌧️", "Light rain"),
    63: ("🌧️", "Rain"),
    65: ("🌧️", "Heavy rain"),
    71: ("🌨️", "Light snow"),
    73: ("❄️", "Snow"),
    75: ("❄️", "Heavy snow"),
    80: ("🌦️", "Rain showers"),
    81: ("🌧️", "Rain showers"),
    82: ("⛈️", "Heavy showers"),
    85: ("🌨️", "Snow showers"),
    86: ("❄️", "Heavy snow"),
    95: ("⛈️", "Thunderstorm"),
    96: ("⛈️", "Thunderstorm with hail"),
    99: ("⛈️", "Heavy thunderstorm")
}

def get_weather(city):
    geo = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={
            "name": city,
            "count": 1,
            "language": "en",
            "format": "json"
        },
        timeout=20
    )
    geo.raise_for_status()

    places = geo.json().get("results", [])
    if not places:
        return None

    place = places[0]

    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "timezone": "auto",
            "forecast_days": 7,
            "current": (
                "temperature_2m,relative_humidity_2m,"
                "apparent_temperature,precipitation,"
                "weather_code,wind_speed_10m,wind_direction_10m"
            ),
            "hourly": (
                "temperature_2m,precipitation_probability,"
                "relative_humidity_2m"
            ),
            "daily": (
                "weather_code,temperature_2m_max,"
                "temperature_2m_min,sunrise,sunset,"
                "uv_index_max,precipitation_probability_max"
            )
        },
        timeout=20
    )
    response.raise_for_status()

    return place, response.json()


st.markdown("""
<div class="hero">
    <p class="green">● LIVE WEATHER DASHBOARD</p>
    <h1 style="font-size:48px;">🟢 WeatherNow 3.0</h1>
    <h3>THE WEATHER, REIMAGINED.</h3>
    <p>Real-time weather intelligence for anywhere in the world.</p>
</div>
""", unsafe_allow_html=True)

st.write("")

with st.form("search"):
    city = st.text_input(
        "SEARCH LOCATION",
        value=st.session_state.get("city", "Pune"),
        placeholder="Enter a city..."
    )
    submit = st.form_submit_button(
        "⌕ GET WEATHER",
        use_container_width=True
    )

if submit:
    st.session_state.city = city.strip()

if "city" not in st.session_state:
    st.session_state.city = "Pune"

try:
    with st.spinner("Connecting to weather satellites..."):
        result = get_weather(st.session_state.city)

    if result is None:
        st.error("Location not found. Try another city.")
    else:
        place, data = result
        current = data["current"]
        daily = data["daily"]
        hourly = data["hourly"]

        emoji, description = WEATHER.get(
            current["weather_code"],
            ("🌡️", "Weather conditions")
        )

        st.write("")
        st.subheader(
            f"📍 {place['name']}, {place.get('country', '')}"
        )

        left, right = st.columns([1.5, 1])

        with left:
            st.markdown(f"""
            <div class="card">
                <div style="font-size:75px;">{emoji}</div>
                <div class="temperature">
                    {current['temperature_2m']}°C
                </div>
                <h3>{description}</h3>
                <p>Feels like {current['apparent_temperature']}°C</p>
                <p>Local time: {current['time']}</p>
            </div>
            """, unsafe_allow_html=True)

        with right:
            st.metric(
                "💧 HUMIDITY",
                f"{current['relative_humidity_2m']}%"
            )
            st.metric(
                "💨 WIND SPEED",
                f"{current['wind_speed_10m']} km/h"
            )
            st.metric(
                "🌧️ PRECIPITATION",
                f"{current['precipitation']} mm"
            )
            st.metric(
                "🧭 WIND DIRECTION",
                f"{current['wind_direction_10m']}°"
            )

        st.divider()
        st.subheader("📅 7-DAY FORECAST")

        cols = st.columns(7)

        for i in range(7):
            icon, desc = WEATHER.get(
                daily["weather_code"][i],
                ("🌡️", "Weather")
            )
            day = datetime.fromisoformat(
                daily["time"][i]
            ).strftime("%a")

            with cols[i]:
                st.markdown(f"""
                <div class="day-card">
                    <b>{day}</b>
                    <h2>{icon}</h2>
                    <b class="green">
                        {daily['temperature_2m_max'][i]}°
                    </b>
                    <p>{daily['temperature_2m_min'][i]}°</p>
                </div>
                """, unsafe_allow_html=True)

        st.divider()
        st.subheader("🕒 24-HOUR FORECAST")

        times = hourly["time"]
        start = times.index(current["time"]) if current["time"] in times else 0
        end = min(start + 24, len(times))

        hourly_df = pd.DataFrame({
            "Time": [
                datetime.fromisoformat(t).strftime("%H:%M")
                for t in times[start:end]
            ],
            "Temperature": hourly["temperature_2m"][start:end],
            "Rain chance": hourly["precipitation_probability"][start:end]
        })

        st.line_chart(
            hourly_df.set_index("Time")["Temperature"]
        )

        st.dataframe(
            hourly_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()
        st.subheader("☀️ SUNRISE & SUNSET")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "🌅 SUNRISE",
            daily["sunrise"][0].split("T")[1]
        )
        c2.metric(
            "🌇 SUNSET",
            daily["sunset"][0].split("T")[1]
        )
        c3.metric(
            "☀️ MAX UV INDEX",
            daily["uv_index_max"][0]
        )

except requests.RequestException:
    st.error("Weather service unavailable. Please check your internet.")
except (KeyError, ValueError, IndexError):
    st.error("Could not process weather data. Please try again.")

st.divider()

st.markdown("""
<div style="text-align:center; padding:20px;">
    <h3 style="color:#39ff88;">WeatherNow 3.0</h3>
    <p>Designed & Developed by Jayesh Somavanshi</p>
    <p>Python • Streamlit • Open-Meteo API</p>
</div>
""", unsafe_allow_html=True)
