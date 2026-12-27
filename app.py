
import streamlit as st
import requests
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="WeatherNow 2.0",
    page_icon="🌤️",
    layout="wide"
)

# ---------- DESIGN ----------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg,#07111b,#102b35,#07111b);
    color: white;
}
.block-container {
    max-width: 1100px;
    padding-top: 2rem;
}
h1,h2,h3,p,label {
    color: #f1f7f5 !important;
}
.hero {
    background: linear-gradient(120deg,#123b43,#102331);
    padding: 28px;
    border-radius: 22px;
    border: 1px solid #285d59;
    margin-bottom: 25px;
}
.hero h1 {
    color: #52e5ad !important;
    font-size: 42px;
}
.metric {
    background: #122b35;
    border: 1px solid #28534f;
    padding: 18px;
    border-radius: 16px;
    text-align: center;
}
.metric h2 {
    color: #52e5ad !important;
}
.weather-main {
    background: linear-gradient(135deg,#16464b,#122c40);
    padding: 30px;
    border-radius: 22px;
    text-align: center;
    border: 1px solid #32736a;
}
.weather-main h1 {
    font-size: 65px;
    color: #52e5ad !important;
}
div.stButton > button {
    background: #52e5ad;
    color: #07111b;
    border-radius: 12px;
    border: none;
    font-weight: bold;
}
div.stButton > button:hover {
    background: #8af5ca;
    color: #07111b;
}
</style>
""", unsafe_allow_html=True)

# ---------- WEATHER DATA ----------
ICONS = {
    0: "☀️", 1: "🌤️", 2: "⛅", 3: "☁️",
    45: "🌫️", 48: "🌫️",
    51: "🌦️", 53: "🌦️", 55: "🌧️",
    61: "🌧️", 63: "🌧️", 65: "🌧️",
    71: "🌨️", 73: "❄️", 75: "❄️",
    80: "🌦️", 81: "🌧️", 82: "⛈️",
    85: "🌨️", 86: "❄️",
    95: "⛈️", 96: "⛈️", 99: "⛈️"
}

DESCRIPTIONS = {
    0: "Clear Sky",
    1: "Mainly Clear",
    2: "Partly Cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Fog",
    51: "Light Drizzle",
    53: "Drizzle",
    55: "Heavy Drizzle",
    61: "Light Rain",
    63: "Rain",
    65: "Heavy Rain",
    71: "Light Snow",
    73: "Snow",
    75: "Heavy Snow",
    80: "Rain Showers",
    81: "Rain Showers",
    82: "Heavy Rain Showers",
    85: "Snow Showers",
    86: "Heavy Snow",
    95: "Thunderstorm",
    96: "Thunderstorm with Hail",
    99: "Heavy Thunderstorm"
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
        timeout=15
    )
    geo.raise_for_status()

    results = geo.json().get("results", [])

    if not results:
        return None, None

    place = results[0]

    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "timezone": "auto",
            "forecast_days": 7,
            "current": (
                "temperature_2m,relative_humidity_2m,"
                "apparent_temperature,is_day,precipitation,"
                "weather_code,wind_speed_10m"
            ),
            "hourly": (
                "temperature_2m,precipitation_probability,"
                "weather_code"
            ),
            "daily": (
                "weather_code,temperature_2m_max,"
                "temperature_2m_min,sunrise,sunset,"
                "precipitation_probability_max"
            )
        },
        timeout=20
    )

    response.raise_for_status()
    return place, response.json()


# ---------- HEADER ----------
st.markdown("""
<div class="hero">
    <h1>🌤️ WeatherNow 2.0</h1>
    <p>Your world. Your weather. Your forecast.</p>
    <p style="color:#52e5ad !important;">
        LIVE WEATHER DASHBOARD
    </p>
</div>
""", unsafe_allow_html=True)

# ---------- SEARCH ----------
st.subheader("🔍 Search Your City")

col1, col2 = st.columns([4, 1])

with col1:
    city = st.text_input(
        "Enter city name",
        placeholder="Try Pune, Mumbai, London..."
    )

with col2:
    st.write("")
    st.write("")
    search = st.button("Search Weather", use_container_width=True)

if "recent" not in st.session_state:
    st.session_state.recent = []

if search:
    if not city.strip():
        st.warning("Please enter a city name.")
    else:
        try:
            with st.spinner("Fetching live weather..."):
                place, data = get_weather(city.strip())

            if place is None:
                st.error("City not found. Please try another city.")
            else:
                st.session_state.weather_place = place
                st.session_state.weather_data = data

                recent = st.session_state.recent
                if place["name"] not in recent:
                    recent.insert(0, place["name"])
                st.session_state.recent = recent[:5]

        except requests.RequestException:
            st.error("Weather service unavailable. Check your internet.")

# ---------- DISPLAY WEATHER ----------
if "weather_data" in st.session_state:

    place = st.session_state.weather_place
    data = st.session_state.weather_data

    current = data["current"]
    hourly = data["hourly"]
    daily = data["daily"]

    name = place["name"]
    country = place.get("country", "")

    temp = current["temperature_2m"]
    feels = current["apparent_temperature"]
    humidity = current["relative_humidity_2m"]
    wind = current["wind_speed_10m"]
    code = current["weather_code"]

    icon = ICONS.get(code, "🌤️")
    description = DESCRIPTIONS.get(code, "Weather conditions")

    st.write("")

    # Main weather card
    st.markdown(f"""
    <div class="weather-main">
        <h2>{name}, {country}</h2>
        <div style="font-size:75px;">{icon}</div>
        <h1>{temp}°C</h1>
        <h3>{description}</h3>
        <p>Feels like {feels}°C</p>
        <p style="color:#52e5ad !important;">
            Local time: {current['time'].replace('T', ' ')}
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    # Weather metrics
    st.subheader("📊 Current Weather Details")

    c1, c2, c3, c4 = st.columns(4)

    metrics = [
        ("🌡️ Temperature", f"{temp}°C"),
        ("💧 Humidity", f"{humidity}%"),
        ("💨 Wind Speed", f"{wind} km/h"),
        ("🌧️ Precipitation", f"{current['precipitation']} mm")
    ]

    for col, (label, value) in zip([c1, c2, c3, c4], metrics):
        with col:
            st.markdown(
                f'<div class="metric"><p>{label}</p>'
                f'<h2>{value}</h2></div>',
                unsafe_allow_html=True
            )

    # Hourly forecast
    st.write("")
    st.subheader("⏰ Next 24 Hours Forecast")

    times = hourly["time"][:24]
    temperatures = hourly["temperature_2m"][:24]

    hourly_df = pd.DataFrame({
        "Time": [
            datetime.fromisoformat(t).strftime("%H:%M")
            for t in times
        ],
        "Temperature (°C)": temperatures
    })

    st.line_chart(
        hourly_df.set_index("Time"),
        use_container_width=True
    )

    # 7-day forecast
    st.write("")
    st.subheader("📅 7-Day Weather Forecast")

    for i in range(len(daily["time"])):
        day = datetime.fromisoformat(
            daily["time"][i]
        ).strftime("%A, %d %b")

        day_code = daily["weather_code"][i]
        day_icon = ICONS.get(day_code, "🌤️")
        day_desc = DESCRIPTIONS.get(
            day_code, "Weather conditions"
        )

        with st.container(border=True):
            d1, d2, d3 = st.columns([2, 1, 2])

            d1.write(f"**{day}**")
            d2.write(f"{day_icon} {day_desc}")
            d3.write(
                f"**{daily['temperature_2m_max'][i]}°C** / "
                f"{daily['temperature_2m_min'][i]}°C"
            )

            st.caption(
                f"Rain probability: "
                f"{daily['precipitation_probability_max'][i]}%"
            )

    # Sunrise and sunset
    st.write("")
    st.subheader("🌅 Sun Information")

    s1, s2 = st.columns(2)

    sunrise = datetime.fromisoformat(
        daily["sunrise"][0]
    ).strftime("%I:%M %p")

    sunset = datetime.fromisoformat(
        daily["sunset"][0]
    ).strftime("%I:%M %p")

    with s1:
        st.markdown(
            f'<div class="metric"><h2>🌅 Sunrise</h2>'
            f'<h2>{sunrise}</h2></div>',
            unsafe_allow_html=True
        )

    with s2:
        st.markdown(
            f'<div class="metric"><h2>🌇 Sunset</h2>'
            f'<h2>{sunset}</h2></div>',
            unsafe_allow_html=True
        )

# ---------- RECENT SEARCHES ----------
if st.session_state.recent:
    st.write("")
    st.subheader("🕘 Recent Searches")
    st.write(" • ".join(st.session_state.recent))

# ---------- FOOTER ----------
st.write("")
st.divider()

st.markdown("""
<center>
    <p style="color:#52e5ad !important;">
        WeatherNow 2.0
    </p>
    <p>Built with Python and Streamlit</p>
    <p>Weather data powered by Open-Meteo</p>
</center>
""", unsafe_allow_html=True)
