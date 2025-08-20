import 'package:flutter/material.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:flutter_app/home_screen.dart';
import 'package:flutter_app/login_screen.dart';
import 'package:firebase_auth/firebase_auth.dart';
// import 'package:flutter_app/firebase_notification_service.dart';
import 'firebase_options.dart';  // Add this import for web configuration

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Firebase.initializeApp(
    options: DefaultFirebaseOptions.currentPlatform,  // Set the Firebase configuration here
  );
  // await FirebaseNotificationService().initNotifications();
  runApp(MyApp());
}

class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'Smart Irrigation',
      theme: ThemeData(primarySwatch: Colors.green),
      home: FirebaseAuth.instance.currentUser == null ? LoginScreen() : HomeScreen(),
    );
  }
}