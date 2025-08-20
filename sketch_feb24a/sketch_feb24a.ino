#include <WiFi.h>
#include <FirebaseESP8266.h>
#include <ESP8266WiFi.h>
#include <DHT.h>

// WiFi Credentials
#define WIFI_SSID "SSN"
#define WIFI_PASSWORD "Ssn1!Som2@Sase3#"

// Firebase Credentials
#define FIREBASE_HOST "https://aqua-grow-7f813-default-rtdb.asia-southeast1.firebasedatabase.app"
#define FIREBASE_AUTH "Uwz6kKeo91LM3CW4TqtjpCS1bHO6jkhlFndNjYXi"

// DHT11 Setup
#define DHTPIN D2
#define DHTTYPE DHT11
DHT dht(DHTPIN, DHTTYPE);

// Soil Moisture Sensor
#define SOIL_SENSOR_1 A0

LED (Pump Status Indicator)
#define LED_PIN D5

// Firebase Object
FirebaseData firebaseData;

void setup() {
  Serial.begin(9600);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  
  // Connecting to WiFi
  Serial.print("Connecting to WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    Serial.print(".");
    delay(1000);
  }
  Serial.println("\nConnected to WiFi");

  // Connecting to Firebase
  Firebase.begin(FIREBASE_HOST, FIREBASE_AUTH);
  Firebase.reconnectWiFi(true);

  // Initializing DHT Sensor
  dht.begin();


  // Set LED pin as output
  pinMode(LED_PIN, OUTPUT);
}


void loop() {
  // Reading Sensor Data
  int soilMoisture = analogRead(SOIL_SENSOR_1);
  float temperature = dht.readTemperature();
  float humidity = dht.readHumidity();

  if (isnan(temperature) || isnan(humidity)) {
    Serial.println("Failed to read from DHT sensor!");
    return;
  }

  // Print Data
  Serial.print("Soil Moisture: "); Serial.println(soilMoisture);
  Serial.print("Temperature: "); Serial.print(temperature); Serial.println("°C");
  Serial.print("Humidity: "); Serial.print(humidity); Serial.println("%");

  // Send Data to Firebase with Correct Path
  Firebase.setInt(firebaseData, "/SmartIrrigationSystem/Sensors/SoilMoisture", soilMoisture);
  Firebase.setFloat(firebaseData, "/SmartIrrigationSystem/Sensors/Temperature", temperature);
  Firebase.setFloat(firebaseData, "/SmartIrrigationSystem/Sensors/Humidity", humidity);
  Serial.println("Data sent to Firebase!");

 // 🔁 Get Pump Status from Firebase & Control LED
  if (Firebase.getInt(firebaseData, "/SmartIrrigationSystem/PumpStatus")) {
    int pumpStatus = firebaseData.intData(); // 0 or 1
    digitalWrite(LED_PIN, pumpStatus == 1 ? HIGH : LOW);
    Serial.print("Pump Status (LED): "); Serial.println(pumpStatus == 1 ? "ON" : "OFF");
  } else {
    Serial.println("Failed to read PumpStatus from Firebase");
  }
  digitalWrite(LED_PIN, HIGH);
  // Wait 10 seconds before sending again
  delay(10000);
}














// // ===================================================================================================================================================
// // esp32 board

// // #include <WiFi.h>
// // #include <FirebaseESP32.h>
// // #include <DHT.h>

// // // WiFi Credentials
// // #define WIFI_SSID "SSN"
// // #define WIFI_PASSWORD "Ssn1!Som2@Sase3#"

// // // Firebase Credentials
// // #define FIREBASE_HOST "https://aqua-grow-7f813-default-rtdb.asia-southeast1.firebasedatabase.app"
// // #define FIREBASE_AUTH "Uwz6kKeo91LM3CW4TqtjpCS1bHO6jkhlFndNjYXi"

// // // DHT11 Setup
// // #define DHTPIN 4   // GPIO Pin connected to DHT11
// // #define DHTTYPE DHT11
// // DHT dht(DHTPIN, DHTTYPE);

// // // Soil Moisture Sensor
// // #define SOIL_SENSOR_1 36

// // // LED (Pump Status Indicator)
// // #define LED_PIN 2 

// // // Firebase Object
// // FirebaseData firebaseData;

// // void setup() {
// //   Serial.begin(115200);
// //   WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  
// //   // Connecting to WiFi
// //   Serial.print("Connecting to WiFi");
// //   while (WiFi.status() != WL_CONNECTED) {
// //     Serial.print(".");
// //     delay(1000);
// //   }
// //   Serial.println("\nConnected to WiFi");

// //   // Connecting to Firebase
// //   Firebase.begin(FIREBASE_HOST, FIREBASE_AUTH);
// //   Firebase.reconnectWiFi(true);

// //   // Initializing DHT Sensor
// //   dht.begin();


// //   // Set LED pin as output
// //   pinMode(LED_PIN, OUTPUT);
// // }


// // void loop() {
// //   // Reading Sensor Data
// //   int soilMoisture = analogRead(SOIL_SENSOR_1);
// //   float temperature = dht.readTemperature();
// //   float humidity = dht.readHumidity();

// //   if (isnan(temperature) || isnan(humidity)) {
// //     Serial.println("Failed to read from DHT sensor!");
// //     return;
// //   }

// //   // Print Data
// //   Serial.print("Soil Moisture: "); Serial.println(soilMoisture);
// //   Serial.print("Temperature: "); Serial.print(temperature); Serial.println("°C");
// //   Serial.print("Humidity: "); Serial.print(humidity); Serial.println("%");

// //   // Send Data to Firebase with Correct Path
// //   Firebase.setInt(firebaseData, "/SmartIrrigationSystem/Sensors/SoilMoisture", soilMoisture);
// //   Firebase.setFloat(firebaseData, "/SmartIrrigationSystem/Sensors/Temperature", temperature);
// //   Firebase.setFloat(firebaseData, "/SmartIrrigationSystem/Sensors/Humidity", humidity);
// //   Serial.println("Data sent to Firebase!");

// //  // 🔁 Get Pump Status from Firebase & Control LED
// //   if (Firebase.getInt(firebaseData, "/SmartIrrigationSystem/PumpStatus")) {
// //     int pumpStatus = firebaseData.intData(); // 0 or 1
// //     digitalWrite(LED_PIN, pumpStatus == 1 ? HIGH : LOW);
// //     Serial.print("Pump Status (LED): "); Serial.println(pumpStatus == 1 ? "ON" : "OFF");
// //   } else {
// //     Serial.println("Failed to read PumpStatus from Firebase");
// //   }
  
// //   // Wait 10 seconds before sending again
// //   delay(10000);
// // }

