# AquaGrow – Smart Irrigation System

### **Optimizing water usage with IoT, Machine Learning, and Cloud Integration**

---

## **Overview**
AquaGrow is an innovative **Smart Irrigation System** designed to improve water efficiency and crop management through **real-time environmental monitoring**, **machine learning predictions**, and **user-friendly interfaces**. This system integrates **IoT sensors**, a **Flutter mobile app**, and a **Flask web dashboard**, all connected via **Firebase Cloud**.

---

## **Features**
- **IoT Integration**
  - Soil Moisture Sensors (**ESP32**)
  - Temperature & Humidity Sensors (**DHT11**)
  - Weather data from API (**Sunny, Cloudy, Rainy**)
- **Machine Learning**
  - **Random Forest Classifier** for irrigation prediction
  - Trained on a synthetic dataset with **crop type**, **weather**, and **environmental conditions**
- **Cloud-Based Storage**
  - **Firebase** for real-time data synchronization
- **Flutter Mobile App**
  - **User authentication**
  - **Live sensor data visualization**
  - **Crop selection & manual irrigation control**
  - **Push notifications** for irrigation alerts
- **Web Dashboard (Flask)**
  - Real-time **charts** for soil moisture, temperature, humidity
  - **Pump activity visualization** (Pie charts)
  - **Historical trends & last 3 readings**
- **Manual Pump Control**
  - Updates **pump status in real-time**
  - Prototype demo with **LED indicator**

---

## **System Architecture**
- **IoT Layer:** Collects soil moisture, temperature, and humidity data  
- **Cloud Layer:** Firebase for data storage and real-time updates  
- **ML Layer:** Random Forest model predicts irrigation requirement  
- **Application Layer:** Flutter app and Flask dashboard for user interaction  

---

## **Tech Stack**
- **Hardware:** ESP32, DHT11 Sensor, Soil Moisture Sensor, LED  
- **Software:**
  - **Backend:** Python, Flask, Firebase SDK  
  - **Mobile App:** Flutter  
  - **Web:** HTML, CSS, Flask  
  - **Database:** Firebase Realtime Database  
- **Machine Learning:** Scikit-learn (Random Forest, XGBoost, Logistic Regression, Neural Network)  
- **Cloud:** Firebase Hosting, Firebase Authentication  
- **Other:** Weather API integration  

---

## **Machine Learning Model**
- **Dataset:** Synthetic dataset with features:
  - Soil Moisture (%)  
  - Temperature (°C)  
  - Humidity (%)  
  - Crop Type (Wheat, Corn, Rice)  
  - Weather Condition (Sunny, Cloudy, Rainy)  
- **Models Evaluated:** Random Forest, XGBoost, Logistic Regression, Neural Network, Stacking Ensemble  
- **Best Model:** **Random Forest Classifier (Accuracy: 97%)**  
- **Evaluation Metrics:** Accuracy, Precision, Recall, F1-score, ROC Curve  

---

## **Mobile App Features**
- **Login & Authentication**  
- **Live Sensor Data**  
- **Irrigation Control (Manual/Auto)**  
- **Crop Selection**  
- **Notifications (Irrigation alerts)**  

---

##  **Web Dashboard Features**
- **Real-time Sensor Charts**  
- **Historical Data Visualization**  
- **Pump Activity (Pie Chart)**  
- **Last Three Readings Display**  

---

## **Workflow**
1. Sensors collect **real-time soil moisture, temperature, humidity**  
2. Data sent to **Firebase**  
3. **ML Model** predicts irrigation requirement  
4. Result updates in **Firebase**  
5. **Flutter App & Web Dashboard** display status & notifications  
6. Users can manually control the pump  

