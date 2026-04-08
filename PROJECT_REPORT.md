# Technical Project Report: Smart City Rescue System 🚑

**Title:** Smart City Rescue System using Agentic AI with Reinforcement Learning, Constraint Satisfaction and Adversarial Search on Real-Time Map Data

---

## 📄 Abstract

The **Smart City Rescue System** is a mission-critical platform designed to solve the complex challenge of urban emergency response. By leveraging a multi-agent system powered by **Reinforcement Learning (RL)**, **Constraint Satisfaction Problems (CSP)**, and **Adversarial Search**, the platform automates the optimal allocation of medical resources. The system integrates real-time map data from OpenStreetMap and custom routing logic to ensure that every emergency is matched with the most suitable hospital and nearest available ambulance unit, minimizing response time and maximizing patient survival rates.

---

## ⚙️ System Architecture

### 1. Hybrid AI Dispatch Engine
The core of the system is an **Agentic AI** framework that utilizes three distinct methodologies:
- **Reinforcement Learning (RL)**: Implemented in `rl_agent.py`, the agent learns optimal hospital selection policies by evaluating historical success rates and current facility loads.
- **Constraint Satisfaction (CSP)**: The `csp_solver.py` ensures that all assignments adhere to strict constraints, such as hospital specialty requirements (e.g., Cardiac, Trauma) and dynamic bed capacity.
- **Adversarial Search**: The `adversarial_search.py` module evaluates competitive dispatch scenarios, ensuring the system selects the most robust path even in high-stress, multi-incident environments.

### 2. Real-Time Data Layer
- **Interactive Mapping**: Powered by Leaflet.js, the system visualizes the entire city’s medical infrastructure.
- **Geocoding & Routing**: Utilizes OSRM (Open Source Routing Machine) for real-time path calculation and Nominatim for automated address verification of new facilities.
- **Heatmap Visualization**: Implements persistent history tracking to identify city-wide emergency hotspots.

### 3. Administrative & Operator Dashboards
- **User Dashboard (`index.html`)**: Provides a seamless interface for citizens and operators to trigger emergencies and monitor live rescue progress.
- **Admin Dashboard (`admin.html`)**: Offers comprehensive oversight, including live fleet analytics, facility approval workflows, and CSV-based data reporting for city authorities.

---

## 🚀 Key Technical Innovations

### 1. Seamless Multi-Channel Notifications
The system features a dual-layer notification engine:
- **Native Browser Push Alerts**: For immediate, high-priority awareness within the command center.
- **Brevo Email Alerts**: For persistent, guaranteed notification of critical dispatch events and administrative updates.

### 2. Smart Resource Optimization
By tracking real-time **Bed Capacity** and **Current Load**, the AI prevents hospital overcrowding, ensuring that emergency patients are always directed to facilities that can provide immediate care.

### 3. Cinematic Command Center UI
The entire platform has been modernized with a **Dark-Mode Glassmorphic Design**, utilizing hardware-accelerated CSS mesh backgrounds and responsive layouts to ensure a high-fidelity, professional experience.

---

## 🏁 Conclusion

The **Smart City Rescue System** represents a significant advancement in AI-driven urban infrastructure. By combining academic methodologies with professional-grade web engineering, the system provides a scalable, reliable, and intelligent solution for the foundational challenge of modern city management: saving lives through technical excellence.

---

**Project Lead:** ResqAI Mission Intelligence  
**Technologies:** Python, Flask, SQLite, JavaScript, Leaflet.js, Brevo  
**Date:** March 2026
