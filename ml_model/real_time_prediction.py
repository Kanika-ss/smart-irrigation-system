import firebase_admin
from firebase_admin import credentials, db
import pandas as pd
import joblib
import json
import requests
import time
from datetime import datetime, timedelta 

# Initialize Firebase Admin SDK 
if not firebase_admin._apps:
    cred = credentials.Certificate("flask_web/aqua-grow-7f813-firebase-adminsdk-fbsvc-8cb46902c7.json")
    firebase_admin.initialize_app(cred, {"databaseURL": "https://aqua-grow-7f813-default-rtdb.asia-southeast1.firebasedatabase.app"})


# Load the trained model and scaler
model = joblib.load("ml_model/models/best_model.pkl")
scaler = joblib.load("ml_model/models/scaler.pkl")

with open("ml_model/results/feature_categories.json") as f:
    categories = json.load(f)

# Define numerical and categorical features
numerical_features = ["SoilMoisture", "Temperature", "Humidity"]
crop_categories = [col.replace("Crop_", "") for col in categories["crop"]]
weather_categories = [col.replace("Weather_", "") for col in categories["weather"]]

# Weather API setup
API_KEY = "a1479a58e6434e648cd73523251003"
LOCATION = "Chennai"

def get_weather():
    url = f"http://api.weatherapi.com/v1/current.json?key={API_KEY}&q={LOCATION}"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        condition = data['current']['condition']['text'].lower()
        return classify_weather(condition)
    except requests.RequestException as e:
        print("Weather API Error:", e)
        print("Attempting to fetch weather from cache...")
        return get_cached_weather()

def get_cached_weather():
    ref = db.reference("SmartIrrigationSystem/Cache/4")
    cached_weather = ref.child("CurrentWeather").get()
    if cached_weather:
        print(f"Using cached weather data: {cached_weather}")
        return cached_weather
    else:
        print("No cached weather data found, returning default value.")
        return "Partly Cloudy"  # Default weather if nothing is cached


def classify_weather(condition):
    if "sunny" in condition:
        return "Sunny"
    elif "partly" in condition:
        return "Partly Cloudy"
    elif "cloudy" in condition:
        return "Cloudy"
    elif "rain" in condition:
        return "Rainy"
    return "Unknown"

def update_weather():
    weather_status = get_weather()
    db.reference("/SmartIrrigationSystem/Weather").set({"CurrentWeather": weather_status})
    return weather_status

def update_cache(new_data):
    cache_ref = db.reference("/SmartIrrigationSystem/Cache")
    cache = cache_ref.get() or []

    # Append new data
    cache.append(new_data)

    # Keep only the last 5 entries
    if len(cache) > 5:
        cache = cache[-5:]

    # Update in Firebase
    cache_ref.set(cache)

def notify_farmer(message):
    notif_ref = db.reference("SmartIrrigationSystem/Notifications")
    notif_data = {
        "message": message,
        "timestamp": datetime.now().strftime("%d %b %Y %I:%M %p")
    }
    notif_ref.push(notif_data)


def fetch_data_from_firebase():
    ref = db.reference("SmartIrrigationSystem")
    data = ref.get()
    if not data:
        return None

    # Prefer live sensor data first
    if data.get("Sensors") and "SoilMoisture" in data["Sensors"]:
        print("Live sensor data available.")
        return data

    # If live data is missing, fallback to cache
    cache = data.get("Cache", [])
    if not cache:
        print("No cached sensor data available.")
        return None

    # Get the latest entry from cache
    latest_entry = max(cache, key=lambda x: x["Timestamp"])

    latest_time = datetime.fromisoformat(latest_entry["Timestamp"])
    now = datetime.now()

    if now - latest_time > timedelta(hours=1):
        print("Cached data is too old (>1hr). Skipping prediction.")
        notify_farmer("Emergency Alert: Live sensor is missing for more than 1 hour.")
        return None

    print("Using cached sensor data for prediction.")
    notify_farmer("Emergency Alert: Live sensor data is missing. Using cached sensor data for irrigation decision.")

    # Build fake "Sensors" data from cache for rest of the code
    fallback_data = {
        "Sensors": {
            "SoilMoisture": latest_entry["SoilMoisture"],
            "Temperature": latest_entry["Temperature"],
            "Humidity": latest_entry["Humidity"]
        },
        "SelectedCrop": data.get("SelectedCrop", "Rice"),
        "Weather": data.get("Weather", {"CurrentWeather": "Partly Cloudy"})
    }

    return fallback_data



def preprocess_data(data):
    # Prepare input row
    sample_input = {
        "SoilMoisture": data["Sensors"]["SoilMoisture"],
        "Temperature": data["Sensors"]["Temperature"],
        "Humidity": data["Sensors"]["Humidity"],
    }

    # Encode crop selection (One-Hot Encoding)
    selected_crop = data["SelectedCrop"]
    for crop in crop_categories:
        sample_input[f"Crop_{crop}"] = 1 if crop == selected_crop else 0

    # Encode weather selection
    weather_condition = data["Weather"]["CurrentWeather"]
    for weather in weather_categories:
        sample_input[f"Weather_{weather}"] = 1 if weather == weather_condition else 0

    # Convert to DataFrame
    sample_df = pd.DataFrame([sample_input])

    # Apply scaling
    sample_df[numerical_features] = scaler.transform(sample_df[numerical_features])
    return sample_df


def predict_pump_status():
    data = fetch_data_from_firebase()
    if not data:
        print("No data found in Firebase.")
        return

    # Preprocess data and make prediction
    processed_data = preprocess_data(data)
    predicted_pump_status = model.predict(processed_data)[0]
    pump_status_bool = bool(predicted_pump_status)
    
    # Store prediction back in Firebase
    db.reference("SmartIrrigationSystem/Prediction").set(pump_status_bool)
    print(f"Pump Status Updated: {pump_status_bool}")


# Main loop
while True:
    try:
        # Update weather and cache every 10 minutes
        update_weather()

        # Fetch new sensor data for cache
        ref1 = db.reference("/SmartIrrigationSystem/Sensors")
        soil_moisture = ref1.child("SoilMoisture").get() or 0
        temperature = ref1.child("Temperature").get() or 0
        humidity = ref1.child("Humidity").get() or 0

        ref2 = db.reference("/SmartIrrigationSystem/Weather")
        weather = ref2.child("CurrentWeather").get() or "Partly Cloudy"

        # Add to cache
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        sensor_data = {
            "timestamp": now,
            "SoilMoisture": soil_moisture,
            "Temperature": temperature,
            "Humidity": humidity,
            "CurrentWeather": weather
        }
        update_cache(sensor_data)

        # Perform prediction after updating data
        predict_pump_status()

    except Exception as e:
        print(f"Error during cycle: {e}")

    time.sleep(30)  # Wait for 10 minutes before next cycle