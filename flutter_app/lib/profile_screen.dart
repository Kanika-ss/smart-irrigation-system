import 'package:flutter/material.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:flutter_app/login_screen.dart';

class ProfileScreen extends StatelessWidget {
  final User user = FirebaseAuth.instance.currentUser!;

  @override
  Widget build(BuildContext context) {
    return Drawer(
      child: Column(
        children: [
          _buildHeader(),
          // ListTile(
          //   leading: Icon(Icons.person, color: Colors.blue),
          //   title: Text("Edit Profile"),
          //   onTap: () {
          //     // Implement Edit Profile Functionality
          //   },
          // ),
          // ListTile(
          //   leading: Icon(Icons.settings, color: Colors.green),
          //   title: Text("Settings"),
          //   onTap: () {
          //     // Implement Settings Page Navigation
          //   },
          // ),
          // Divider(),
          ListTile(
            leading: Icon(Icons.logout, color: Colors.red),
            title: Text("Logout", style: TextStyle(fontWeight: FontWeight.bold)),
            onTap: () => _confirmLogout(context),
          ),
        ],
      ),
    );
  }

  Widget _buildHeader() {
    return UserAccountsDrawerHeader(
      decoration: BoxDecoration(
        gradient: LinearGradient(colors: [Colors.green, Colors.teal]), // Updated gradient color
      ),
      accountName: Text(
        user.displayName ?? "User",
        style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
      ),
      accountEmail: Text(user.email!),
      currentAccountPicture: CircleAvatar(
        backgroundColor: Colors.white,
        child: user.photoURL != null
            ? ClipOval(child: Image.network(user.photoURL!, fit: BoxFit.cover, width: 90, height: 90))
            : Text(
                user.email![0].toUpperCase(),
                style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold, color: Colors.green),
              ),
      ),
    );
  }

  void _confirmLogout(BuildContext context) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: Text("Logout"),
        content: Text("Are you sure you want to logout?"),
        actions: [
          TextButton(
            child: Text("Cancel", style: TextStyle(color: const Color.fromARGB(255, 83, 83, 83))),
            onPressed: () => Navigator.pop(context),
          ),
          TextButton(
            child: Text("Logout", style: TextStyle(color: Colors.red)),
            onPressed: () async {
              await FirebaseAuth.instance.signOut();
              Navigator.pushReplacement(context, MaterialPageRoute(builder: (context) => LoginScreen()));
            },
          ),
        ],
      ),
    );
  }
}
