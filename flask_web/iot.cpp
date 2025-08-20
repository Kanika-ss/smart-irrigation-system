#include <WiFi.h>
#include <FirebaseESP32.h>

// WiFi Credentials
const char* ssid = "Your_WiFi_Name";
const char* password = "Your_WiFi_Password";

// Firebase Credentials
#define FIREBASE_HOST "your-firebase-database-url.firebaseio.com"
#define FIREBASE_AUTH "your-firebase-auth-key"

FirebaseData firebaseData;

#define SOIL_SENSOR_PIN A0
#define RELAY_PIN D5

int soilMoistureValue;
int threshold = 500;  // Adjust based on soil moisture sensor calibration

void setup() {
  Serial.begin(115200);
  pinMode(SOIL_SENSOR_PIN, INPUT);
  pinMode(RELAY_PIN, OUTPUT);

  // Initialize WiFi
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(1000);
    Serial.println("Connecting to WiFi...");
  }
  Serial.println("Connected to WiFi");

  // Initialize Firebase
  Firebase.begin(FIREBASE_HOST, FIREBASE_AUTH);
}

void loop() {
  // Read soil moisture value
  soilMoistureValue = analogRead(SOIL_SENSOR_PIN);
  Serial.println("Soil Moisture Value: " + String(soilMoistureValue));

  // Send sensor data to Firebase
  Firebase.setInt(firebaseData, "/soilMoisture", soilMoistureValue);

  // Check for manual irrigation command
  if (Firebase.getBool(firebaseData, "/irrigationStatus")) {
    digitalWrite(RELAY_PIN, HIGH);  // Turn on pump
    Serial.println("Irrigation Started");
  } else {
    digitalWrite(RELAY_PIN, LOW);   // Turn off pump
    Serial.println("Irrigation Stopped");
  }

  delay(2000); // Delay for sensor reading
}
