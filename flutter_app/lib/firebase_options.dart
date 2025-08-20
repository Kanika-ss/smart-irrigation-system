import 'package:firebase_core/firebase_core.dart' show FirebaseOptions;

class DefaultFirebaseOptions {
  static FirebaseOptions get currentPlatform {
    // Replace with your Firebase web configuration
    return const FirebaseOptions(
      apiKey: "AIzaSyB46bDIiXw3Jn-xNcPf1AtiPEFWRzIc_po",
      authDomain: "aqua-grow-7f813.firebaseapp.com",
      databaseURL: "https://aqua-grow-7f813-default-rtdb.asia-southeast1.firebasedatabase.app",
      projectId: "aqua-grow-7f813",
      storageBucket: "aqua-grow-7f813.firebasestorage.app",
      messagingSenderId: "766228666831",
      appId: "1:766228666831:web:7a7ef4099984e297209aba",
      measurementId: "G-8DC44REZ3N"
    );
  }
}
