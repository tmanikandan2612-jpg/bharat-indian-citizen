# Smart Bharat – AI-Powered Civic Companion

Smart Bharat is a state-of-the-art Generative AI-powered civic platform designed to promote digital inclusion, streamline grievance registration, and enhance interaction between citizens and government departments.

This full-stack application utilizes a **Python Flask backend** and a **Modern HTML5 / Vanilla CSS / ES6 JavaScript Single Page Application (SPA)** frontend, rendering it highly performant, accessible, and lightweight.

---

## 🌟 Key Features

1. **AI-Assisted Routing & Classification**:
   - Analyzes complaint descriptions dynamically in real-time.
   - Automatically suggests the appropriate department, category, and priority (e.g. classifying "potholes" under the Public Works Department with high urgency).
2. **GPS Geolocation Intelligence**:
   - Integrates browser Geolocation APIs to retrieve device coordinates.
   - Utilizes OpenStreetMap Nominatim APIs to perform reverse-geocoding, converting latitude/longitude into human-readable physical addresses.
   - Employs Leaflet maps for interactive coordinate mapping and draggable pins.
   - Maps nearby support centers (Police, Hospitals, Municipal Offices) relative to the citizen's GPS coordinates.
3. **Voice-Assisted Digital Inclusion**:
   - Employs native browser Web Speech APIs (`SpeechRecognition` & `SpeechSynthesis`) to facilitate voice-to-text queries and spoken voice responses.
   - Supports translation and vocal feedback in English, Hindi (हिन्दी), Tamil (தமிழ்), Telugu (తెలుగు), and Marathi (मराठी) to assist citizens with varying literacy levels.
4. **Role-Based Workspaces & Dashboards**:
   - **Citizen**: Submit complaints, earn contribution points, view resolution timelines, and chat with the AI companion.
   - **Officer**: Manage department-specific queues, plan routes using GPS pins, upload mock resolution proofs, and submit remarks.
   - **Admin / Super Admin**: Monitor analytics graphs, configure system parameters, view database status logs, and configure active GenAI model engines.

---

## 🚀 Setup & Execution

### 1. Prerequisites
Ensure you have **Python 3.8+** installed on your system.

### 2. Quick Start
No complex compilation or Node.js environment is required. Execute the application using standard Python commands:

1. Open your terminal/PowerShell in the project workspace root:
   ```bash
   python app.py
   ```
2. The database will automatically initialize (as a local `smart_bharat.db` SQLite file) and seed default account profiles.
3. Open your browser and navigate to:
   [http://127.0.0.1:5000/](http://127.0.0.1:5000/)

---

## 👤 Seeding Test Profiles

Use these credentials to sign in and test individual workflow dashboards:

| Role | Username | Password | Notes / Assignments |
| :--- | :--- | :--- | :--- |
| **Citizen** | `citizen` | `password` | Can file complaints, use AI Companion, view progress, and earn reward points. |
| **Officer** | `officer_muni` | `password` | Assigned to Municipal Corporation complaints. |
| **Officer** | `officer_elec` | `password` | Assigned to Electricity Board complaints. |
| **Officer** | `officer_road` | `password` | Assigned to Public Works Department (Roads) complaints. |
| **Admin** | `admin` | `password` | Can inspect all database records, view global stats, and see Chart.js analytics. |
| **Super Admin** | `superadmin` | `password` | System configuration, system audit logs, and API options. |

---

## 🛠 Tech Stack Details
- **Backend**: Python 3.13 / Flask / SQLite3 / SQLAlchemy / Web API Services
- **Frontend**: Single Page Application, Custom Vanilla CSS Grid and Variables, ES6 JavaScript, Leaflet.js, Chart.js
- **GenAI**: Client-side Web Speech APIs, local semantic analysis models with toggleable options for OpenAI API configurations.
