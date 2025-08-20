import 'package:flutter/material.dart';
import 'package:firebase_database/firebase_database.dart';
import 'dart:async';
import 'package:intl/intl.dart';

class NotificationsScreen extends StatefulWidget {
  @override
  _NotificationsScreenState createState() => _NotificationsScreenState();
}

class _NotificationsScreenState extends State<NotificationsScreen> {
  final DatabaseReference _dbRef = FirebaseDatabase.instance.ref();
  List<String> notifications = [];

  bool? _predicted;
  bool? _pumpStatus;
  Timer? _monitorTimer;

  DateTime? _mismatchStartTime;
  String? _lastMessage;

  @override
  void initState() {
    super.initState();
    _fetchNotificationsList();
    _ensureNotificationsNodeExists();
    _monitorStatusContinuously();
  }

  @override
  void dispose() {
    _monitorTimer?.cancel();
    super.dispose();
  }

  void _fetchNotificationsList() {
    _dbRef.child("SmartIrrigationSystem/Notifications").onValue.listen((event) {
      final value = event.snapshot.value;
      print("Fetched Notifications: $value");

      if (value != null && value is List) {
        setState(() {
          notifications = value
              .where((item) => item != null)
              .map((item) => item.toString())
              .toList()
              .reversed
              .toList();
        });
      }
    });
  }

  void _monitorStatusContinuously() {
    _monitorTimer = Timer.periodic(Duration(minutes: 1), (timer) async {
      await _checkMismatchAndNotify();
    });

    // Initial fast check
    Future.delayed(Duration(seconds: 2), () {
      _checkMismatchAndNotify();
    });
  }

  Future<void> _checkMismatchAndNotify() async {
    final predictedSnapshot = await _dbRef.child("SmartIrrigationSystem/Prediction").get();
    final pumpStatusSnapshot = await _dbRef.child("SmartIrrigationSystem/PumpStatus").get();

    if (predictedSnapshot.exists && pumpStatusSnapshot.exists) {
      _predicted = predictedSnapshot.value == true;
      _pumpStatus = pumpStatusSnapshot.value == true;

      print("Prediction: $_predicted, PumpStatus: $_pumpStatus");

      final now = DateTime.now();
      final timeStr = DateFormat('hh:mm a').format(now);
      final dateStr = DateFormat('dd MMM yyyy').format(now);

      String? currentMessage;

      if (_predicted == true && _pumpStatus == false) {
        currentMessage = "[$dateStr $timeStr] Turn on the pump";
      } else if (_predicted == false && _pumpStatus == true) {
        currentMessage = "[$dateStr $timeStr] Turn off the pump";
      } else {
        // _mismatchStartTime = null;
        return;
      }

  //     if (_lastMessage == currentMessage) {
  //       if (_mismatchStartTime != null &&
  //           now.difference(_mismatchStartTime!).inMinutes >= 15) {
  //         print("Mismatch > 15 mins. Saving notification again.");
  //         await _saveNotification(currentMessage);
  //         _mismatchStartTime = now;
  //       }
  //     } else {
  //       _lastMessage = currentMessage;
  //       _mismatchStartTime = now;
  //       print("New mismatch detected. Saving notification.");
  //       await _saveNotification(currentMessage);
  //     }
  //   } else {
  //     print("Predicted or PumpStatus not found in DB.");
  //   }
  // }

    final snapshot = await _dbRef.child("SmartIrrigationSystem/Notifications").get();
    List<dynamic> existing = [];

    if (snapshot.exists && snapshot.value is List) {
      existing = List.from(snapshot.value as List);
    }

    String? lastMessage = existing.isNotEmpty ? existing.last.toString() : null;

    if (lastMessage != null && lastMessage.contains(']')) {
      // Extract timestamp and content from last message
      final regex = RegExp(r'\[(.*?)\] (.+)');
      final match = regex.firstMatch(lastMessage);

      if (match != null) {
        String timestampStr = match.group(1)!; // e.g. "11 Apr 2025 04:30 PM"
        String lastContent = match.group(2)!;
        
        DateTime lastTime = DateFormat('dd MMM yyyy hh:mm a').parse(timestampStr);
        String currentContent = currentMessage.substring(currentMessage.indexOf(']') + 2);
        
        if (currentContent == lastContent) {
          if (now.difference(lastTime).inMinutes >= 15) {
            print("Same message >15 mins. Saving again.");
            await _saveNotification(currentMessage);
          } else {
            print("Same message <15 mins. Skipping save.");
          }
        } else {
          print("New mismatch message. Saving immediately.");
          await _saveNotification(currentMessage);
        }
      } else {
        print("Regex failed to match last message. Saving new one.");
        await _saveNotification(currentMessage);
      }
    } else {
      // No previous message exists
      print("No previous message. Saving.");
      await _saveNotification(currentMessage);
    }
  } else {
    print("Prediction or PumpStatus not found.");
  }
}

  Future<void> _saveNotification(String message) async {
    final snapshot = await _dbRef.child("SmartIrrigationSystem/Notifications").get();
    List<dynamic> existing = [];

    if (snapshot.exists && snapshot.value is List) {
      existing = List.from(snapshot.value as List);
    }

    existing.add(message);

    if (existing.length > 20) {
      existing = existing.sublist(existing.length - 20);
    }

    await _dbRef.child("SmartIrrigationSystem/Notifications").set(existing);
    print("Notification saved: $message");
  }

  Future<void> _ensureNotificationsNodeExists() async {
    final snapshot = await _dbRef.child("SmartIrrigationSystem/Notifications").get();

    if (!snapshot.exists) {
      print("Notifications node not found. Initializing it as empty list.");
      await _dbRef.child("SmartIrrigationSystem/Notifications").set([]);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text("Notifications", style: TextStyle(fontWeight: FontWeight.bold)),
        backgroundColor: Colors.green[700],
      ),
      body: notifications.isEmpty
          ? Center(
              child: Text(
                "No notifications yet",
                style: TextStyle(fontSize: 18, color: Colors.grey),
              ),
            )
          : ListView.builder(
              padding: EdgeInsets.all(12),
              itemCount: notifications.length,
              itemBuilder: (context, index) {
                return _buildNotificationCard(notifications[index]);
              },
            ),
    );
  }

  Widget _buildNotificationCard(String message) {
    IconData icon = Icons.info;
    Color iconColor = Colors.blue;

    if (message.toLowerCase().contains("turn on")) {
      icon = Icons.water_drop;  // Green icon for "Turn on"
      iconColor = Colors.blue;

    } else if (message.toLowerCase().contains("turn off")) {
      icon = Icons.water_drop; // Red icon for "Turn off"
      iconColor = Colors.grey;
    }

    return Card(
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      elevation: 3,
      margin: EdgeInsets.only(bottom: 12),
      child: ListTile(
        leading: Icon(icon, color: iconColor, size: 32),
        title: Text(
          message,
          style: TextStyle(fontSize: 16, fontWeight: FontWeight.w500),
        ),
        contentPadding: EdgeInsets.symmetric(vertical: 8, horizontal: 16),
      ),
    );
  }
}
