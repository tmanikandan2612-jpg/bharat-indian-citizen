import os
import json
import sqlite3
from datetime import datetime
from flask import Flask, request, jsonify, render_template, session, redirect, url_for

app = Flask(__name__)
app.secret_key = "smart_bharat_super_secret_key"
DATABASE = "smart_bharat.db"

# Database initialization
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    # Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL,
        language TEXT DEFAULT 'English',
        points INTEGER DEFAULT 0
    )
    """)
    
    # Complaints table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS complaints (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        category TEXT NOT NULL,
        department TEXT NOT NULL,
        status TEXT DEFAULT 'Submitted',
        priority TEXT DEFAULT 'Medium',
        latitude REAL,
        longitude REAL,
        address TEXT,
        image_url TEXT,
        ai_analysis TEXT,
        citizen_id INTEGER,
        officer_id INTEGER,
        created_at TEXT NOT NULL,
        resolved_at TEXT,
        resolution_proof TEXT,
        remarks TEXT,
        FOREIGN KEY(citizen_id) REFERENCES users(id),
        FOREIGN KEY(officer_id) REFERENCES users(id)
    )
    """)
    
    # Notifications table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        message TEXT NOT NULL,
        is_read INTEGER DEFAULT 0,
        created_at TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    
    # Chat history table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        message TEXT NOT NULL,
        response TEXT NOT NULL,
        language TEXT DEFAULT 'English',
        created_at TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    
    # Pre-populate seed data if empty
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        # Passwords stored in plain text for local dashboard demo simplicity (or simple hashing in real apps)
        users = [
            ("citizen", "citizen@bharat.gov.in", "password", "Citizen", "English", 120),
            ("officer_elec", "electricity@bharat.gov.in", "password", "Officer", "English", 0),
            ("officer_muni", "municipal@bharat.gov.in", "password", "Officer", "English", 0),
            ("officer_road", "pwd@bharat.gov.in", "password", "Officer", "English", 0),
            ("admin", "admin@bharat.gov.in", "password", "Admin", "English", 0),
            ("superadmin", "superadmin@bharat.gov.in", "password", "Super Admin", "English", 0)
        ]
        cursor.executemany("""
        INSERT INTO users (username, email, password, role, language, points)
        VALUES (?, ?, ?, ?, ?, ?)
        """, users)
        
        # Populate initial dummy complaints for visual analytics
        now = datetime.now().isoformat()
        complaints = [
            ("Street Light Broken on MG Road", "The street light near post 12 is completely broken and it is dark at night, causing safety concerns.", "Electricity", "Electricity Board", "Submitted", "High", 12.9716, 77.5946, "MG Road, Bengaluru, Karnataka", "/static/images/mock_light.jpg", '{"urgency": "High", "confidence": 0.95}', 1, 2, now, None, None, None),
            ("Potholes near Market area", "Heavy rain has caused a huge crater in the main market road. Vehicles are getting damaged.", "Roads", "Public Works Department", "In Progress", "Critical", 12.9784, 77.6408, "Indiranagar Market, Bengaluru, Karnataka", "/static/images/mock_road.jpg", '{"urgency": "Critical", "confidence": 0.89}', 1, 4, now, None, None, "Scheduled for repaving this Friday."),
            ("Open garbage pile near school", "Garbage is dumped outside the Primary Public School causing flies and health hazards.", "Sanitation", "Municipal Corporation", "Resolved", "Medium", 12.9592, 77.5727, "Jayanagar 4th Block, Bengaluru, Karnataka", "/static/images/mock_garbage.jpg", '{"urgency": "Medium", "confidence": 0.98}', 1, 3, now, now, "/static/images/resolved_garbage.jpg", "Cleaned by the sanitation department, waste bin installed.")
        ]
        cursor.executemany("""
        INSERT INTO complaints (title, description, category, department, status, priority, latitude, longitude, address, image_url, ai_analysis, citizen_id, officer_id, created_at, resolved_at, resolution_proof, remarks)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, complaints)
        
    conn.commit()
    conn.close()

# Routes
@app.route("/")
def index():
    return render_template("index.html")

# Authentication APIs
@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.json
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", "Citizen")
    language = data.get("language", "English")
    
    if not username or not email or not password:
        return jsonify({"error": "Missing credentials"}), 400
        
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        INSERT INTO users (username, email, password, role, language, points)
        VALUES (?, ?, ?, ?, ?, 0)
        """, (username, email, password, role, language))
        conn.commit()
        
        # Get user details
        cursor.execute("SELECT id, username, email, role, language, points FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        user_dict = dict(user)
        session["user"] = user_dict
        return jsonify({"message": "Registration successful", "user": user_dict}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "Username or Email already exists"}), 400
    finally:
        conn.close()

@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id, username, email, password, role, language, points FROM users 
    WHERE username = ? OR email = ?
    """, (username, username))
    user = cursor.fetchone()
    conn.close()
    
    if user and user["password"] == password:
        user_dict = dict(user)
        del user_dict["password"]
        session["user"] = user_dict
        return jsonify({"message": "Login successful", "user": user_dict})
    else:
        return jsonify({"error": "Invalid credentials"}), 401

@app.route("/api/auth/logout", methods=["POST"])
def logout():
    session.pop("user", None)
    return jsonify({"message": "Logged out successfully"})

@app.route("/api/auth/status", methods=["GET"])
def auth_status():
    if "user" in session:
        return jsonify({"authenticated": True, "user": session["user"]})
    return jsonify({"authenticated": False})

# Location Nearby Services Mock API
@app.route("/api/location/nearby", methods=["GET"])
def nearby_services():
    lat = float(request.args.get("lat", 12.9716))
    lng = float(request.args.get("lng", 77.5946))
    
    # Mock nearby government offices relative to coordinates
    services = [
        {"name": "Municipal Corporation Sub-Office", "type": "Municipal", "lat": lat + 0.004, "lng": lng - 0.003, "distance": "0.5 km", "phone": "+91 80 2235 1234"},
        {"name": "M.G. Road Police Station", "type": "Police", "lat": lat - 0.005, "lng": lng + 0.002, "distance": "0.7 km", "phone": "+91 80 2294 2200"},
        {"name": "Government Civil Hospital", "type": "Hospital", "lat": lat + 0.008, "lng": lng + 0.006, "distance": "1.2 km", "phone": "+91 80 2226 5500"},
        {"name": "Electricity Board Subdivision office", "type": "Electricity", "lat": lat - 0.002, "lng": lng - 0.006, "distance": "0.8 km", "phone": "+91 80 2228 3333"},
        {"name": "Public Works Department Division 1", "type": "Roads", "lat": lat + 0.001, "lng": lng + 0.007, "distance": "1.0 km", "phone": "+91 80 2237 4444"}
    ]
    return jsonify(services)

# AI Complaint Classifier API
@app.route("/api/ai/analyze", methods=["POST"])
def ai_analyze():
    data = request.json
    title = data.get("title", "")
    description = data.get("description", "")
    
    text = f"{title} {description}".lower()
    
    # Local Rule-based smart classification fallback
    category = "Sanitation"
    department = "Municipal Corporation"
    priority = "Medium"
    confidence = 0.92
    
    if any(k in text for k in ["light", "electricity", "transformer", "wire", "power", "blackout", "shock"]):
        category = "Electricity"
        department = "Electricity Board"
        priority = "High" if "wire" in text or "shock" in text else "Medium"
    elif any(k in text for k in ["road", "pothole", "manhole", "crater", "pavement", "bridge", "asphalt"]):
        category = "Roads"
        department = "Public Works Department"
        priority = "Critical" if "accident" in text or "open" in text else "High"
    elif any(k in text for k in ["water", "sewage", "leak", "drain", "pipe", "overflow"]):
        category = "Water & Sewage"
        department = "Water Board"
        priority = "High" if "flooding" in text or "leak" in text else "Medium"
    elif any(k in text for k in ["garbage", "trash", "waste", "smell", "dump", "dirty", "litter"]):
        category = "Sanitation"
        department = "Municipal Corporation"
        priority = "Medium"
    elif any(k in text for k in ["theft", "safety", "fight", "illegal", "security", "robbery"]):
        category = "Public Safety"
        department = "Police Department"
        priority = "High"

    analysis = {
        "category": category,
        "department": department,
        "priority": priority,
        "confidence": confidence,
        "urgency_score": 8 if priority == "Critical" else (6 if priority == "High" else 4)
    }
    
    return jsonify(analysis)

# AI Assistant Chatbot API
@app.route("/api/ai/chat", methods=["POST"])
def ai_chat():
    data = request.json
    message = data.get("message", "").strip().lower()
    lang = data.get("language", "English")
    user_id = session.get("user", {}).get("id")
    
    # Pre-coded intelligence database of schemes & documents
    responses = {
        "scheme": {
            "English": "Here are active schemes: 1. Pradhan Mantri Awas Yojana (Housing). 2. PM Garib Kalyan Anna Yojana (Food support). Type 'documents' for details on how to apply.",
            "Hindi": "सक्रिय योजनाएं: 1. प्रधानमंत्री आवास योजना (आवास)। 2. पीएम गरीब कल्याण अन्न योजना (खाद्य सहायता)। आवेदन करने के लिए 'दस्तावेज' लिखें।",
            "Tamil": "செயலில் உள்ள திட்டங்கள்: 1. பிரதம மந்திரி ஆவாஸ் யோஜனா (வீட்டுவசதி). 2. பிஎம் கரிப் கல்யாண் அன்னா யோஜனா (உணவு உதவி). விண்ணப்பிக்க 'ஆவணங்கள்' என தட்டச்சு செய்யவும்.",
            "Telugu": "క్రియాశీల పథకాలు: 1. ప్రధాన మంత్రి ఆవాస్ యోజన (గృహనిర్మాణం). 2. పిఎం గరీబ్ కళ్యాణ్ అన్న యోజన (ఆహార మద్దతు). దరఖాస్తు చేయడానికి 'పత్రాలు' టైప్ చేయండి.",
            "Marathi": "सक्रिय योजना: १. प्रधानमंत्री आवास योजना (गृहनिर्माण). २. पीएम गरीब कल्याण अन्न योजना (अन्न सहाय्य). अर्ज करण्यासाठी 'कागदपत्रे' टाईप करा."
        },
        "documents": {
            "English": "For most state welfare applications, you will need: 1. Aadhaar Card, 2. Income Certificate, 3. Address Proof (Voter ID or Electricity bill), 4. Passport photos.",
            "Hindi": "अधिकांश कल्याणकारी आवेदनों के लिए आपको चाहिए: 1. आधार कार्ड, 2. आय प्रमाण पत्र, 3. पते का प्रमाण (मतदाता पहचान पत्र या बिजली बिल), 4. पासपोर्ट फोटो।",
            "Tamil": "பெரும்பாலான அரசு திட்டங்களுக்கு தேவை: 1. ஆதார் அட்டை, 2. வருமான சான்றிதழ், 3. முகவரி சான்று (வாக்காளர் அடையாள அட்டை அல்லது மின்சார கட்டணம்), 4. பாஸ்போர்ட் புகைப்படம்.",
            "Telugu": "చాలా సంక్షేమ పథకాలకు కావలసినవి: 1. ఆధార్ కార్డ్, 2. ఆదాయ ధృవీకరణ పత్రం, 3. చిరునామా రుజువు (ఓటరు ఐడి లేదా విద్యుత్ బిల్లు), 4. పాస్‌పోర్ట్ ఫోటోలు.",
            "Marathi": "बहुतांश सरकारी योजनांसाठी आवश्यक कागदपत्रे: १. आधार कार्ड, २. उत्पन्न प्रमाणपत्र, ३. पत्त्याचा पुरावा (मतदार ओळखपत्र किंवा वीज बिल), ४. पासपोर्ट फोटो."
        },
        "complaint": {
            "English": "To track a complaint, navigate to your dashboard and look at the 'Track Complaint Status' panel. If it takes too long, contact support.",
            "Hindi": "शिकायत ट्रैक करने के लिए, अपने डैशबोर्ड पर जाएं और 'शिकायत स्थिति' पैनल देखें।",
            "Tamil": "புகாரைக் கண்காணிக்க, உங்கள் டாஷ்போர்டுக்குச் சென்று 'புகார் நிலை' பேனலைப் பார்க்கவும்.",
            "Telugu": "ఫిర్యాదును ట్రాక్ చేయడానికి, మీ డ్యాష్‌బోర్డ్‌కు వెళ్లి 'ఫిర్యాదు స్థితి' ప్యానెల్‌ను చూడండి.",
            "Marathi": "तक्रार ट्रॅक करण्यासाठी, तुमच्या डॅशबोर्डवर जा आणि 'तक्रार स्थिती' पॅनेल पहा."
        },
        "default": {
            "English": "I am your Smart Bharat Companion. I can guide you through government schemes, document requirements, and complaint logging. Try asking about 'schemes' or 'document checklist'.",
            "Hindi": "मैं आपका स्मार्ट भारत सहायक हूँ। मैं आपको सरकारी योजनाओं, दस्तावेजों की आवश्यकताओं और शिकायत दर्ज करने में मार्गदर्शन कर सकता हूँ। 'योजनाएं' या 'दस्तावेज' पूछकर देखें।",
            "Tamil": "நான் உங்களின் ஸ்மார்ட் பாரத் துணைவன். அரசு திட்டங்கள், ஆவண தேவைகள் மற்றும் புகார்களை பதிவு செய்ய உங்களுக்கு வழிகாட்ட முடியும். 'திட்டங்கள்' அல்லது 'ஆவணங்கள்' பற்றி கேட்கவும்.",
            "Telugu": "నేను మీ స్మార్ట్ భారత్ సహాయకుడిని. నేను మీకు ప్రభుత్వ పథకాలు, పత్రాల అవసరాలు మరియు ఫిర్యాదుల నమోదు ద్వారా మార్గనిర్देशం చేయగలను. 'పథకాలు' లేదా 'పత్రాలు' అడగండి.",
            "Marathi": "मी तुमचा स्मार्ट भारत साथीदार आहे. मी तुम्हाला सरकारी योजना, आवश्यक कागदपत्रे आणि तक्रार नोंदवण्याबाबत मार्गदर्शन करू शकतो. 'योजना' किंवा 'कागदपत्रे' बद्दल विचारून पहा."
        }
    }
    
    # Simple semantic match
    reply_key = "default"
    if "scheme" in message or "yojana" in message or "योजना" in message or "திட்டம்" in message or "పథకం" in message:
        reply_key = "scheme"
    elif "document" in message or "checklist" in message or "proof" in message or "दस्तावेज" in message or "कागद" in message or "ஆவணம்" in message or "పత్ర" in message:
        reply_key = "documents"
    elif "complaint" in message or "track" in message or "status" in message or "शिकायत" in message or "புகார்" in message or "ఫిర్యాదు" in message:
        reply_key = "complaint"
        
    response_text = responses[reply_key].get(lang, responses[reply_key]["English"])
    
    # Store in history if logged in
    if user_id:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
        INSERT INTO chat_history (user_id, message, response, language, created_at)
        VALUES (?, ?, ?, ?, ?)
        """, (user_id, message, response_text, lang, datetime.now().isoformat()))
        conn.commit()
        conn.close()
        
    return jsonify({"response": response_text})

# Complaints APIs
@app.route("/api/complaints", methods=["GET"])
def get_complaints():
    conn = get_db()
    cursor = conn.cursor()
    
    user_id = session.get("user", {}).get("id")
    role = session.get("user", {}).get("role")
    
    if not role:
        # Fallback to returning all public complaints for guest preview
        cursor.execute("SELECT c.*, u.username as citizen_name FROM complaints c JOIN users u ON c.citizen_id = u.id")
    elif role == "Citizen":
        cursor.execute("""
        SELECT c.*, u.username as citizen_name 
        FROM complaints c 
        JOIN users u ON c.citizen_id = u.id 
        WHERE c.citizen_id = ?
        ORDER BY c.id DESC
        """, (user_id,))
    elif role == "Officer":
        # Officers get complaints belonging to their specific department
        # Let's map officer username to department
        cursor.execute("SELECT role, username FROM users WHERE id = ?", (user_id,))
        usr = cursor.fetchone()
        dept = "Municipal Corporation"
        if "elec" in usr["username"]:
            dept = "Electricity Board"
        elif "road" in usr["username"]:
            dept = "Public Works Department"
            
        cursor.execute("""
        SELECT c.*, u.username as citizen_name 
        FROM complaints c 
        JOIN users u ON c.citizen_id = u.id 
        WHERE c.department = ?
        ORDER BY c.id DESC
        """, (dept,))
    else: # Admin or Super Admin
        cursor.execute("SELECT c.*, u.username as citizen_name FROM complaints c JOIN users u ON c.citizen_id = u.id ORDER BY c.id DESC")
        
    complaints = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(complaints)

@app.route("/api/complaints", methods=["POST"])
def create_complaint():
    if "user" not in session:
        return jsonify({"error": "Unauthorized"}), 401
        
    data = request.json
    title = data.get("title")
    description = data.get("description")
    category = data.get("category")
    department = data.get("department")
    priority = data.get("priority", "Medium")
    latitude = data.get("latitude")
    longitude = data.get("longitude")
    address = data.get("address")
    image_url = data.get("image_url", "/static/images/default_complaint.jpg")
    
    if not title or not description or not category or not department:
        return jsonify({"error": "Missing required fields"}), 400
        
    citizen_id = session["user"]["id"]
    now = datetime.now().isoformat()
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Assign a corresponding officer if one exists
    cursor.execute("SELECT id FROM users WHERE role = 'Officer' AND username LIKE ?", (f"%{category[:4].lower()}%",))
    officer = cursor.fetchone()
    officer_id = officer["id"] if officer else None
    
    # Insert Complaint
    cursor.execute("""
    INSERT INTO complaints (
        title, description, category, department, status, priority, 
        latitude, longitude, address, image_url, ai_analysis, citizen_id, officer_id, created_at
    ) VALUES (?, ?, ?, ?, 'Submitted', ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (title, description, category, department, priority, latitude, longitude, address, image_url, json.dumps({"auto": True}), citizen_id, officer_id, now))
    
    # Award contribution points (10 points per complaint submitted)
    cursor.execute("UPDATE users SET points = points + 10 WHERE id = ?", (citizen_id,))
    # Update local session points too
    session["user"]["points"] += 10
    
    # Send system notification
    cursor.execute("""
    INSERT INTO notifications (user_id, message, created_at)
    VALUES (?, ?, ?)
    """, (citizen_id, f"Your complaint '{title}' was registered successfully! +10 Points earned.", now))
    
    conn.commit()
    conn.close()
    
    return jsonify({"message": "Complaint filed successfully", "points": session["user"]["points"]}), 201

@app.route("/api/complaints/<int:cid>/status", methods=["PATCH"])
def update_complaint_status(cid):
    if "user" not in session:
        return jsonify({"error": "Unauthorized"}), 401
        
    data = request.json
    status = data.get("status")
    remarks = data.get("remarks")
    proof = data.get("resolution_proof")
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT citizen_id, title FROM complaints WHERE id = ?", (cid,))
    complaint = cursor.fetchone()
    if not complaint:
        conn.close()
        return jsonify({"error": "Complaint not found"}), 404
        
    resolved_at = datetime.now().isoformat() if status == "Resolved" else None
    
    cursor.execute("""
    UPDATE complaints 
    SET status = ?, remarks = ?, resolution_proof = ?, resolved_at = ?
    WHERE id = ?
    """, (status, remarks, proof, resolved_at, cid))
    
    # Notify Citizen
    citizen_id = complaint["citizen_id"]
    cursor.execute("""
    INSERT INTO notifications (user_id, message, created_at)
    VALUES (?, ?, ?)
    """, (citizen_id, f"Complaint status updated: '{complaint['title']}' is now {status}.", datetime.now().isoformat()))
    
    # Extra points for resolved state
    if status == "Resolved":
        cursor.execute("UPDATE users SET points = points + 20 WHERE id = ?", (citizen_id,))
        
    conn.commit()
    conn.close()
    
    return jsonify({"message": "Complaint status updated successfully"})

@app.route("/api/analytics", methods=["GET"])
def analytics():
    conn = get_db()
    cursor = conn.cursor()
    
    # Total Complaints
    cursor.execute("SELECT COUNT(*) FROM complaints")
    total = cursor.fetchone()[0]
    
    # By Status
    cursor.execute("SELECT status, COUNT(*) FROM complaints GROUP BY status")
    by_status = {r[0]: r[1] for r in cursor.fetchall()}
    
    # By Category
    cursor.execute("SELECT category, COUNT(*) FROM complaints GROUP BY category")
    by_category = {r[0]: r[1] for r in cursor.fetchall()}
    
    # Total users
    cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'Citizen'")
    citizens = cursor.fetchone()[0]
    
    # Average resolution time representation (dummy calculations)
    cursor.execute("SELECT COUNT(*) FROM complaints WHERE status = 'Resolved'")
    resolved_count = cursor.fetchone()[0]
    
    conn.close()
    
    return jsonify({
        "total_complaints": total,
        "status_distribution": by_status,
        "category_distribution": by_category,
        "citizen_count": citizens,
        "resolution_percentage": round((resolved_count / total * 100) if total > 0 else 0, 1),
        "ai_accuracy": 94.6
    })

@app.route("/api/notifications", methods=["GET"])
def get_notifications():
    if "user" not in session:
        return jsonify([])
    user_id = session["user"]["id"]
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM notifications WHERE user_id = ? ORDER BY id DESC LIMIT 10", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

if __name__ == "__main__":
    init_db()
    # Serve images directory creation mock-ups
    os.makedirs(os.path.join(app.root_path, "static", "images"), exist_ok=True)
    app.run(debug=True, port=5000)
