from flask import Flask, render_template, redirect, url_for, request, session, jsonify
import firebase_admin
from firebase_admin import credentials, db
from datetime import timedelta, datetime
import os

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")
app.permanent_session_lifetime = timedelta(minutes=30)

# Firebase setup
if not firebase_admin._apps:
    firebase_json_path = os.getenv("FIREBASE_JSON_PATH")
    cred = credentials.Certificate(firebase_json_path)
    firebase_admin.initialize_app(cred, {
        "databaseURL": "https://aqua-grow-7f813-default-rtdb.asia-southeast1.firebasedatabase.app"
    })

USERS = {
    "kaavviya22@gmail.com": {"password": "Arshu@2210", "name": "Kaavviya"}
}


def log_notification(message):
    timestamp = datetime.now().strftime("%d %b %Y %I:%M %p")
    full_message = f"{timestamp} {message}"

    notif_ref = db.reference("/SmartIrrigationSystem/Notifications")
    current_notifs = notif_ref.get() or []

    # Append and limit to 20
    current_notifs.append(full_message)
    if len(current_notifs) > 20:
        current_notifs = current_notifs[-20:]

    notif_ref.set(current_notifs)



@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        user = USERS.get(email)

        if user and user["password"] == password:
            session.permanent = True
            session["user"] = email
            return redirect(url_for("home"))
        else:
            return render_template("login.html", error="Invalid credentials")
    return render_template("login.html")


@app.route("/home")
def home():
    if "user" not in session:
        return redirect(url_for("login"))
    # update_weather()
    soil_moisture = db.reference("/SmartIrrigationSystem/Sensors/SoilMoisture").get() or 0
    temperature = db.reference("/SmartIrrigationSystem/Sensors/Temperature").get() or 0
    humidity = db.reference("/SmartIrrigationSystem/Sensors/Humidity").get() or 0
    prediction = db.reference("SmartIrrigationSystem/Prediction").get() or False
    pump_status = db.reference("SmartIrrigationSystem/PumpStatus").get() or False
    weather_status = db.reference("/SmartIrrigationSystem/Weather/CurrentWeather").get() or "Unknown"
    selected_crop = db.reference("/SmartIrrigationSystem/SelectedCrop").get() or "rice"

    # Notification Logic
    if prediction and not pump_status:
        log_notification("Turn on the pump")
    elif not prediction and pump_status:
        log_notification("Turn off the pump")

    return render_template("home.html", moisture=soil_moisture, temperature=temperature, humidity=humidity, irrigation=pump_status, weather=weather_status, selected_crop=selected_crop)



@app.route("/set-crop", methods=["POST"])
def set_crop():
    if "user" not in session:
        return jsonify({"error": "Unauthorized"}), 401
    crop = request.json.get("crop")
    db.reference("/SmartIrrigationSystem/SelectedCrop").set(crop)
    return jsonify({"message": "Crop updated successfully"})

@app.route("/toggle")
def toggle_irrigation():
    if "user" not in session:
        return redirect(url_for("login"))
    current_status = db.reference("SmartIrrigationSystem/PumpStatus").get() or False
    db.reference("SmartIrrigationSystem/PumpStatus").set(not current_status)
    return redirect(url_for("home"))

@app.route("/notifications")
def notifications():
    if "user" not in session:
        return redirect(url_for("login"))
    notifs = db.reference("/SmartIrrigationSystem/Notifications").get() or []
    return render_template("notifications.html", notifications=reversed(notifs))

@app.route("/profile")
def profile():
    if "user" not in session:
        return redirect(url_for("login"))
    email = session["user"]
    user = USERS[email]
    return render_template("profile.html", name=user["name"], email=email)




@app.route('/dashboard')
def dashboard():
    ref = db.reference('SmartIrrigationSystem')

    # Fetch current values from Firebase
    sensors = ref.child('Sensors').get()
    pump_status = ref.child('PumpStatus').get()
    cache_data = ref.child('Cache').get() or []

    # Sensor values (default to 0 if missing)
    soil_moisture = sensors.get('SoilMoisture', 0)
    temperature = sensors.get('Temperature', 0)
    humidity = sensors.get('Humidity', 0)

    trend_labels = [entry['timestamp'] for entry in cache_data]
    trend_data = {
        "soil": [entry['SoilMoisture'] for entry in cache_data],
        "temp": [entry['Temperature'] for entry in cache_data],
        "humidity": [entry['Humidity'] for entry in cache_data]
    }

    daily_pump_data = {"on": 4, "off": 2}

    total_time = daily_pump_data['on'] + daily_pump_data['off']
    pump_status_percentage = (daily_pump_data['on'] / total_time) * 100 if total_time else 0  

    return render_template("dashboard.html",
                            active_page="dashboard",
                            soil_moisture=soil_moisture,
                            temperature=temperature,
                            humidity=humidity,
                            trend_labels=trend_labels,
                            trend_data=trend_data,
                            daily_pump_data=daily_pump_data,
                            pump_status_percentage=pump_status_percentage)


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))

@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")

