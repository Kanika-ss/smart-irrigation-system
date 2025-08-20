import 'dart:convert';
import 'package:http/http.dart' as http;

class ApiService {
  static const String baseUrl = "http://10.107.51.145:5000"; // Replace with Flask server IP

  static Future<Map<String, dynamic>> fetchSensorData() async {
    final response = await http.get(Uri.parse("$baseUrl/api/sensor-data"));

    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    } else {
      throw Exception("Failed to load sensor data");
    }
  }

  static Future<bool> toggleIrrigation() async {
    final response = await http.post(Uri.parse("$baseUrl/api/toggle-irrigation"));

    if (response.statusCode == 200) {
      return jsonDecode(response.body)["new_status"];
    } else {
      throw Exception("Failed to toggle irrigation");
    }
  }

  // Utility functions for caching
  static String encodeJson(Map<String, dynamic> data) => jsonEncode(data);
  static Map<String, dynamic> decodeJson(String jsonStr) => jsonDecode(jsonStr);
}
