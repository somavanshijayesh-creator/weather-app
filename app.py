import requests

city = input("Enter city name: ")

url = "https://geocoding-api.open-meteo.com/v1/search"
response = requests.get(url, params={"name": city, "count": 1}, timeout=10)
data = response.json()

if "results" not in data:
    print("City not found. Please check the spelling.")
    raise SystemExit

place = data["results"][0]
print(place["name"], place["country"])

url = "https://api.open-meteo.com/v1/forecast"
params = {
    "latitude": place["latitude"],
    "longitude": place["longitude"],
    "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
}
response = requests.get(url, params=params, timeout=10)
current = response.json()["current"]

print("Temperature:", current["temperature_2m"], "°C")
print("Humidity:", current["relative_humidity_2m"], "%")
print("Wind:", current["wind_speed_10m"], "km/h")
