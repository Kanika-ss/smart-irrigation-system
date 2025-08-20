import 'package:flutter/material.dart';
import 'package:firebase_database/firebase_database.dart';
import 'package:flutter_app/notifications_screen.dart';
import 'package:flutter_app/profile_screen.dart';


class HomeScreen extends StatefulWidget {
  @override
  _HomeScreenState createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final DatabaseReference _dbRef = FirebaseDatabase.instance.ref();
  bool pumpStatus = false;
  String moisture = "Loading...", temperature = "Loading...", humidity = "Loading...", weather = "Loading...";

  String selectedCrop = 'Barley';

  @override
  void initState() {
    super.initState();
    _fetchSensorData();
    _fetchSelectedCrop(); 
  }

  // // Initialize Local Notifications
  // void _initializeNotifications() {
  //   const AndroidInitializationSettings initializationSettingsAndroid =
  //       AndroidInitializationSettings('@mipmap/ic_launcher');

  //   final InitializationSettings initializationSettings =
  //       InitializationSettings(android: initializationSettingsAndroid);

  //   flutterLocalNotificationsPlugin.initialize(initializationSettings);
  // }

  // // Show Notification
  // void _showNotification(String message) async {
  //   const AndroidNotificationDetails androidPlatformChannelSpecifics =
  //       AndroidNotificationDetails(
  //         'pump_status_channel',
  //         'Pump Status',
  //         importance: Importance.high,
  //         priority: Priority.high,
  //       );

  //   const NotificationDetails platformChannelSpecifics =
  //       NotificationDetails(android: androidPlatformChannelSpecifics);

  //   await flutterLocalNotificationsPlugin.show(
  //     0,
  //     'Pump Status Changed',
  //     message,
  //     platformChannelSpecifics,
  //   );
  // }


  void _showNotification(String message) {
    // Show snackbar
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message)),
    );

    // // Optionally also show toast
    // Fluttertoast.showToast(
    //   msg: message,
    //   toastLength: Toast.LENGTH_SHORT,
    //   gravity: ToastGravity.BOTTOM,
    // );
  }



  void _fetchSensorData() {
    _dbRef.child("SmartIrrigationSystem").onValue.listen((event) {
      var data = event.snapshot.value as Map<dynamic, dynamic>?;

      if (data != null) {
        setState(() {
          moisture = data["Sensors"]?["SoilMoisture"]?.toString() ?? "N/A";
          temperature = data["Sensors"]?["Temperature"]?.toString() ?? "N/A";
          humidity = data["Sensors"]?["Humidity"]?.toString() ?? "N/A";
          weather = data["Weather"]?["CurrentWeather"]?.toString() ?? "N/A";
        });

        pumpStatus = data["PumpStatus"] == true;
        
        // Check if pumpStatus in Firebase has changed
        bool newPumpStatus = data["PumpStatus"] == true;
        if (newPumpStatus != pumpStatus) {
          _showNotification("Pump has been turned ${newPumpStatus ? "ON" : "OFF"} externally.");
        }

        bool prediction = data["Prediction"] == true;
        bool currentPumpStatus = data["PumpStatus"] == true;

        // Notify only if they differ and it's a new mismatch
        if (prediction != currentPumpStatus) {
          _showNotification(
            prediction
              ? "Irrigation is recommended but the pump is OFF!"
              : "Irrigation is not needed, but the pump is ON!"
          );
        }
      }
    });
  }

  // Fetch the selected crop from Firebase
  void _fetchSelectedCrop() {
    _dbRef.child("SmartIrrigationSystem/SelectedCrop").get().then((snapshot) {
      if (snapshot.exists) {
        setState(() {
          selectedCrop = snapshot.value.toString();
        });
      }
    });
  }

  // Update the selected crop in Firebase
  void _updateSelectedCrop(String crop) {
    _dbRef.child("SmartIrrigationSystem/SelectedCrop").set(crop);
  }

  void _togglePump(value) {
    _dbRef.child("SmartIrrigationSystem/PumpStatus").set(value);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text("Smart Irrigation", style: TextStyle(fontWeight: FontWeight.bold)),
        backgroundColor: Colors.green[700],
      ),
      drawer: ProfileScreen(),
      body: SingleChildScrollView(
        child: Padding(
          padding: EdgeInsets.all(16.0),
          child: Column(
            children: [
              // Dropdown for selecting crop with Firebase integration
              Card(
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                elevation: 4,
                child: Padding(
                  padding: EdgeInsets.symmetric(vertical: 16, horizontal: 24),
                  child: Row(
                    children: [
                      Text(
                        "Select Crop:",
                        style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                      ),
                      SizedBox(width: 16), // Space between the text and dropdown
                      Expanded(
                        child: DropdownButton<String>(
                          isExpanded: true,
                          value: selectedCrop,
                          onChanged: (String? newValue) {
                            setState(() {
                              selectedCrop = newValue!;
                            });
                            _updateSelectedCrop(selectedCrop); // Update selected crop in Firebase
                          },
                          items: <String>[
                            'Barley', 'Corn', 'Cotton', 'Potato', 'Rice', 'Sorghum',
                            'Soybean', 'Sugarcane', 'Tomato', 'Wheat'
                          ].map<DropdownMenuItem<String>>((String value) {
                            return DropdownMenuItem<String>(
                              value: value,
                              child: Text(value),
                            );
                          }).toList(),
                          style: TextStyle(fontSize: 16, color: Colors.black87),
                          underline: Container(),
                          iconEnabledColor: Colors.green[700],
                          dropdownColor: Colors.white,
                          icon: Icon(Icons.arrow_drop_down, color: Colors.green[700]),
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              SizedBox(height: 20),

              _buildSensorCard(Icons.opacity, "Soil Moisture", "$moisture%"),
              _buildSensorCard(Icons.thermostat, "Temperature", "$temperature°C"),
              _buildSensorCard(Icons.cloud, "Humidity", "$humidity%"),
              _buildSensorCard(Icons.wb_sunny, "Weather", weather),

              SizedBox(height: 20),

              Card(
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                elevation: 4,
                child: Padding(
                  padding: EdgeInsets.symmetric(vertical: 16, horizontal: 24),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text(
                        "Pump Status: ${pumpStatus ? "ON" : "OFF"}",
                        style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                      ),
                      Switch(
                        value: pumpStatus,
                        onChanged: (value) {
                          setState(() => pumpStatus = value);
                          _togglePump(value);
                        },
                        activeColor: Colors.green[700],
                      ),
                    ],
                  ),
                ),
              ),

            ],
          ),
        ),
      ),
      floatingActionButton: FloatingActionButton(
        child: Icon(Icons.notifications, color: Colors.white),
        backgroundColor: Colors.green[700],
        onPressed: () => Navigator.push(
          context,
          MaterialPageRoute(builder: (context) => NotificationsScreen()),
        ),
      ),
    );
  }

  Widget _buildSensorCard(IconData icon, String title, String value) {
    return Card(
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      elevation: 4,
      margin: EdgeInsets.only(bottom: 16),
      child: ListTile(
        leading: Icon(icon, color: Colors.green[700], size: 32),
        title: Text(title, style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
        subtitle: Text(value, style: TextStyle(fontSize: 16, color: Colors.black87)),
      ),
    );
  }
}
