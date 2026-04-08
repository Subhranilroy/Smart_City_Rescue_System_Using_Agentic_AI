from flask import Flask, render_template, request, jsonify, redirect, session
import sqlite3
import math
import random
import csv
import io
from flask import Response
from datetime import datetime

from database import (
    init_db, get_hospitals, get_ambulances, 
    get_fire_stations, get_fire_engines, 
    get_police_stations, get_police_cars
)
from rl_agent import RLAgent
from csp_solver import csp_filter
from adversarial_search import adversarial_choice
import requests

# CONFIGURATION (Innovation #7)
# Replace with your actual Brevo API Key and Admin Email
BREVO_API_KEY = "xkeysib-..." # Your Brevo API Key
ADMIN_EMAIL = "admin@example.com" # Where to send alerts

def send_email_alert(subject, html_content):
    if not BREVO_API_KEY or "xkeysib" not in BREVO_API_KEY:
        print(f"DEBUG: Email logic would fire: {subject}")
        return False
        
    url = "https://api.brevo.com/v3/smtp/email"
    headers = {
        "accept": "application/json",
        "api-key": BREVO_API_KEY,
        "content-type": "application/json"
    }
    payload = {
        "sender": {"name": "ResqAI Alert System", "email": "notifications@resqai.city"},
        "to": [{"email": ADMIN_EMAIL, "name": "Chief Dispatcher"}],
        "subject": subject,
        "htmlContent": html_content
    }
    try:
        requests.post(url, headers=headers, json=payload, timeout=5)
        return True
    except:
        return False

app = Flask(__name__)
app.secret_key = "secret123"

init_db()
agent = RLAgent()

# -------- DISTANCE --------
def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2-lat1)
    dlon = math.radians(lon2-lon1)

    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * \
        math.cos(math.radians(lat2)) * math.sin(dlon/2)**2

    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

# -------- HOME --------
@app.route("/")
def home():
    if "user" not in session:
        return redirect("/login")
    return render_template("index.html")

# -------- LOGIN --------
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]

        conn = sqlite3.connect("rescue.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (u,p))
        user = c.fetchone()
        conn.close()

        if user:
            if user[4] == "blocked":
                return "User Blocked"

            session["user"] = user[1]
            session["role"] = user[3]

            return redirect("/admin" if user[3]=="admin" else "/")

        return "Invalid Login"

    return render_template("login.html")

# -------- LOGOUT --------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# -------- REGISTER --------
@app.route("/register", methods=["POST"])
def register():
    u = request.form["username"]
    p = request.form["password"]

    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("INSERT INTO users (username,password,role,status) VALUES (?,?,?,?)",
              (u,p,"user","active"))
    conn.commit()
    conn.close()

    # Automatic Login (Seamless UX)
    session["user"] = u
    session["role"] = "user"
    
    return redirect("/")

# -------- ADMIN --------
@app.route("/admin")
def admin():
    if session.get("role") != "admin":
        return "Access Denied"

    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()

    c.execute("SELECT * FROM users WHERE role='user'")
    users = c.fetchall()

    hospitals = get_hospitals(status="pending")
    active_hospitals = get_hospitals(status="approved")
    ambulances = get_ambulances()
    
    fire_stations = get_fire_stations()
    fire_engines = get_fire_engines()
    
    police_stations = get_police_stations()
    police_cars = get_police_cars()

    conn.close()

    return render_template("admin.html", 
                           users=users, 
                           hospitals=hospitals, 
                           active_hospitals=active_hospitals,
                           ambulances=ambulances,
                           fire_stations=fire_stations,
                           fire_engines=fire_engines,
                           police_stations=police_stations,
                           police_cars=police_cars)

@app.route("/add_fire_station", methods=["POST"])
def add_fire_station():
    name = request.form["name"]
    lat = request.form["lat"]
    lng = request.form["lng"]
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("INSERT INTO fire_stations (name,lat,lng) VALUES (?,?,?)", (name,lat,lng))
    conn.commit()
    conn.close()
    
    auto_generate_fire_engines(name, lat, lng)
    return redirect("/admin")

@app.route("/add_fire_engine", methods=["POST"])
def add_fire_engine():
    i = request.form["id"]
    lat = request.form["lat"]
    lng = request.form["lng"]
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("INSERT INTO fire_engines VALUES (?,?,?)", (i,lat,lng))
    conn.commit()
    conn.close()
    return redirect("/admin")

@app.route("/add_police_station", methods=["POST"])
def add_police_station():
    name = request.form["name"]
    lat = request.form["lat"]
    lng = request.form["lng"]
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("INSERT INTO police_stations (name,lat,lng) VALUES (?,?,?)", (name,lat,lng))
    conn.commit()
    conn.close()
    
    auto_generate_police_cars(name, lat, lng)
    return redirect("/admin")

@app.route("/add_police_car", methods=["POST"])
def add_police_car():
    i = request.form["id"]
    lat = request.form["lat"]
    lng = request.form["lng"]
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("INSERT INTO police_cars VALUES (?,?,?)", (i,lat,lng))
    conn.commit()
    conn.close()
    return redirect("/admin")

@app.route("/block_user/<int:id>")
def block_user(id):
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("UPDATE users SET status='blocked' WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/admin")

def auto_generate_fire_engines(station_name, lat, lng):
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM fire_engines")
    total = c.fetchone()[0]
    num = random.randint(6, 10)
    prefix = station_name.split()[0][:4].upper()
    for i in range(num):
        lat_off = random.uniform(-0.02, 0.02)
        lng_off = random.uniform(-0.02, 0.02)
        v_id = f"{prefix}-FIRE-{(total + i + 1):03d}"
        c.execute("INSERT INTO fire_engines (id, lat, lng) VALUES (?, ?, ?)", 
                  (v_id, float(lat) + lat_off, float(lng) + lng_off))
    conn.commit()
    conn.close()

def auto_generate_police_cars(station_name, lat, lng):
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM police_cars")
    total = c.fetchone()[0]
    num = random.randint(8, 12)
    prefix = station_name.split()[0][:4].upper()
    for i in range(num):
        lat_off = random.uniform(-0.04, 0.04)
        lng_off = random.uniform(-0.04, 0.04)
        v_id = f"{prefix}-POLICE-{(total + i + 1):03d}"
        c.execute("INSERT INTO police_cars (id, lat, lng) VALUES (?, ?, ?)", 
                  (v_id, float(lat) + lat_off, float(lng) + lng_off))
    conn.commit()
    conn.close()

def auto_generate_ambulances(hosp_name, lat, lng):
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM ambulances")
    total_ambs = c.fetchone()[0]
    
    num_ambulances = random.randint(6, 10)
    hosp_prefix = hosp_name.split()[0][:4].upper()
    
    for i in range(num_ambulances):
        lat_offset = random.uniform(-0.03, 0.03)
        lng_offset = random.uniform(-0.03, 0.03)
        amb_lat = float(lat) + lat_offset
        amb_lng = float(lng) + lng_offset
        amb_id = f"{hosp_prefix}-AMB-{(total_ambs + i + 1):03d}"
        c.execute("INSERT INTO ambulances (id, lat, lng) VALUES (?, ?, ?)", (amb_id, amb_lat, amb_lng))
        
    conn.commit()
    conn.close()

@app.route("/add_hospital", methods=["POST"])
def add_hospital():
    name = request.form["name"]
    lat = request.form["lat"]
    lng = request.form["lng"]
    capacity = request.form.get("capacity", 50)

    specs = ",".join(request.form.getlist("specialties"))
    if not specs: specs = "general"

    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("INSERT INTO hospitals (name,lat,lng,status,capacity,specialties) VALUES (?,?,?,?,?,?)",
              (name,lat,lng,"approved", capacity, specs))
    conn.commit()
    conn.close()
    
    auto_generate_ambulances(name, lat, lng)

    return redirect("/admin")

@app.route("/add_ambulance", methods=["POST"])
def add_ambulance():
    i = request.form["id"]
    lat = request.form["lat"]
    lng = request.form["lng"]

    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("INSERT INTO ambulances VALUES (?,?,?)",(i,lat,lng))
    conn.commit()
    conn.close()

    return redirect("/admin")

@app.route("/approve_hospital/<int:id>")
def approve_hospital(id):
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    
    c.execute("SELECT name, lat, lng FROM hospitals WHERE id=?", (id,))
    hosp = c.fetchone()
    
    c.execute("UPDATE hospitals SET status='approved' WHERE id=?", (id,))
    conn.commit()
    conn.close()
    
    if hosp:
        auto_generate_ambulances(hosp[0], hosp[1], hosp[2])
        # Trigger Email Alert
        send_email_alert(
            f"✅ Hospital Approved: {hosp[0]}",
            f"""<div style='font-family:sans-serif; padding:20px; border:1px solid #eee; border-radius:10px;'>
                 <h2 style='color:#10b981;'>Facility Registration Finalized</h2>
                 <p>Hospital <b>{hosp[0]}</b> has been successfully approved and integrated into the Smart City Rescue UI.</p>
                 <p><b>Coordinates:</b> {hosp[1]}, {hosp[2]}</p>
                 <p>Initial ambulance fleet has been radially deployed around the facility.</p>
                </div>"""
        )
        
    return redirect("/admin")

@app.route("/reject_hospital/<int:id>")
def reject_hospital(id):
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("DELETE FROM hospitals WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/admin")

@app.route("/edit_facility", methods=["POST"])
def edit_facility():
    data = request.json
    f_id = data.get("id")
    f_type = data.get("type") # 'hospital', 'fire', 'police'
    name = data.get("name")
    lat = data.get("lat")
    lng = data.get("lng")
    
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    
    if f_type == "hospital":
        capacity = data.get("capacity", 50)
        specs = data.get("specialties", "general")
        c.execute("UPDATE hospitals SET name=?, lat=?, lng=?, capacity=?, specialties=? WHERE id=?",
                  (name, lat, lng, capacity, specs, f_id))
    elif f_type == "fire":
        c.execute("UPDATE fire_stations SET name=?, lat=?, lng=? WHERE id=?",
                  (name, lat, lng, f_id))
    elif f_type == "police":
        c.execute("UPDATE police_stations SET name=?, lat=?, lng=? WHERE id=?",
                  (name, lat, lng, f_id))
    
    conn.commit()
    conn.close()
    return jsonify({"status": "success"})

# -------- API --------
@app.route("/get_hospitals")
def get_hospitals_api():
    from database import get_hospitals as db_get_hospitals
    data = db_get_hospitals(status='approved')
    return jsonify([{
        "id": h[0],
        "name": h[1],
        "lat": h[2],
        "lng": h[3],
        "capacity": h[5],
        "load": h[6],
        "specialties": h[7] if len(h) > 7 else "general"
    } for h in data])

@app.route("/get_fire_stations")
def get_fire_stations_api():
    from database import get_fire_stations as db_get_fire
    data = db_get_fire()
    return jsonify([{"name":h[1],"lat":h[2],"lng":h[3]} for h in data])

@app.route("/get_police_stations")
def get_police_stations_api():
    from database import get_police_stations as db_get_police
    data = db_get_police()
    return jsonify([{"name":h[1],"lat":h[2],"lng":h[3]} for h in data])

@app.route("/log_emergency", methods=["POST"])
def log_emergency():
    data = request.json
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("INSERT INTO emergency_log (lat, lng, hospital, type) VALUES (?, ?, ?, ?)", 
              (data["lat"], data["lng"], "User Map-Click", "General"))
    conn.commit()
    conn.close()
    return jsonify({"status": "logged"})

@app.route("/get_heatmap")
def get_heatmap():
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("SELECT lat, lng FROM emergency_log")
    points = c.fetchall()
    conn.close()
    return jsonify([[p[0], p[1], 1.0] for p in points])

@app.route("/get_stats")
def get_stats():
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    
    c.execute("SELECT COUNT(*) FROM hospitals WHERE status='approved'")
    h_count = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM fire_stations")
    f_count = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM police_stations")
    p_count = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM ambulances")
    a_count = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM emergency_log WHERE DATE(timestamp) = DATE('now')")
    e_today = c.fetchone()[0]
    
    c.execute("SELECT SUM(capacity), SUM(current_load) FROM hospitals WHERE status='approved'")
    cap_data = c.fetchone()
    total_cap = cap_data[0] if cap_data[0] else 1
    total_load = cap_data[1] if cap_data[1] else 0
    occ_per = round((total_load / total_cap) * 100, 1)

    conn.close()
    return jsonify({
        "hospitals": h_count,
        "fire_stations": f_count,
        "police_stations": p_count,
        "ambulances": a_count,
        "emergencies_today": e_today,
        "occupancy": occ_per
    })

@app.route("/get_history")
def get_history():
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("SELECT hospital, type, lat, lng, timestamp FROM emergency_log ORDER BY timestamp DESC")
    logs = c.fetchall()
    conn.close()
    return jsonify([{"hospital":l[0], "type":l[1], "lat":l[2], "lng":l[3], "time":l[4]} for l in logs])

@app.route("/export_fleet")
def export_fleet():
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("SELECT * FROM ambulances")
    ambs = c.fetchall()
    conn.close()
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Ambulance ID', 'Latitude', 'Longitude'])
    for amb in ambs:
        writer.writerow(amb)
    
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-disposition": "attachment; filename=fleet_report.csv"}
    )

@app.route("/search_hospital", methods=["POST"])
def search():
    name = request.json["name"]

    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("SELECT * FROM hospitals WHERE name LIKE ?",('%'+name+'%',))
    data = c.fetchall()
    conn.close()

    return jsonify([{"name":h[1],"lat":h[2],"lng":h[3]} for h in data])

@app.route("/register_hospital", methods=["POST"])
def register_hospital():
    data = request.json

    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("INSERT INTO hospitals (name,lat,lng,status,capacity) VALUES (?,?,?,?,?)",
              (data["name"],data["lat"],data["lng"],"pending", data.get("capacity", 100)))
    conn.commit()
    conn.close()

    return {"message":"Request sent for approval"}

# -------- AI RECOMMEND (Multi-Agency) --------
@app.route("/recommend", methods=["POST"])
def recommend():
    data = request.json
    lat = data["location"]["lat"]
    lng = data["location"]["lng"]
    etype = data.get("emergency_type", "general")

    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()

    # Determine Agency based on emergency type mapping
    fire_types = ["fire", "residential", "industrial", "forest", "electric", "gas", "vehicle"]
    police_types = ["police", "robbery", "assault", "theft", "riots", "search", "traffic"]
    
    if etype in fire_types:
        agency_table = "fire_stations"
        vehicle_table = "fire_engines"
        agency_icon = "🚒"
        subject_label = "Firebrigade"
    elif etype in police_types:
        agency_table = "police_stations"
        vehicle_table = "police_cars"
        agency_icon = "🚔"
        subject_label = "Police Jeep"
    else:
        # Medical / General
        agency_table = "hospitals"
        vehicle_table = "ambulances"
        agency_icon = "🚑"
        subject_label = "Ambulance"

    # Fetch Base Data
    if agency_table == "hospitals":
        c.execute("SELECT * FROM hospitals WHERE status='approved'")
    else:
        c.execute(f"SELECT * FROM {agency_table}")
    agencies = c.fetchall()

    c.execute(f"SELECT * FROM {vehicle_table}")
    vehicles = c.fetchall()
    conn.close()

    if not agencies:
        return jsonify({"error": "No facilities available"}), 400

    # AI Optimization / Specialty Weighting (Functional Keywords Only)
    specialties = {
        "cardiac": ["HEART", "CARDIAC", "ICU", "CARDIOLOGY"],
        "trauma": ["TRAUMA", "SURGERY", "EMERGENCY", "CASUALTY"],
        "fire": ["STATION", "RESCUE", "ENGINE"],
        "residential": ["STATION", "LOCAL"],
        "industrial": ["INDUSTRIAL", "STATION", "MANCHESHWAR"],
        "electric": ["STATION", "POWER"],
        "gas": ["STATION", "HAZMAT", "CHEMICAL"],
        "breathing": ["VENTILATOR", "PULMONARY", "CHEST"],
        "poisoning": ["TOXICOLOGY", "POISON", "DETOX"],
        "stroke": ["NEUROLOGY", "STROKE", "BRAIN"],
        "general": ["CLINIC", "GENERAL", "OPD"],
        "police": ["PRECINCT", "POLICE", "STATION"],
        "riots": ["HEADQUARTERS", "CONTROL"],
        "assault": ["PATROL", "QUICK", "RESPONSE"]
    }
    keywords = specialties.get(etype.lower(), [])

    def weighted_score(h):
        dist = haversine(lat, lng, h[2], h[3])
        
        # 🏥 Specialty Matching for Medical Emergencies
        if agency_table == "hospitals":
            h_specs = h[7].lower() if len(h) > 7 else "general"
            
            # Mapping etype (user selected) to DB specialty keywords
            medical_map = {
                "breathing": "ventilator",
                "poisoning": "toxicology",
                "stroke": "neurology"
            }
            lookup_type = medical_map.get(etype.lower(), etype.lower())
            
            # If the specific capability is NOT in this hospital's list, add a huge penalty
            if lookup_type not in h_specs:
                dist += 10.0 # 10km penalty for lack of specialty
            
            # Keywords fallback (extra weighting for name match)
            if keywords and not any(k.lower() in h[1].lower() for k in keywords):
                dist += 1.0
                
            # Proportional Load Penalty (Load Balancing) - Up to 2km penalty for high occupancy
            occupancy_rate = h[6] / h[5] if h[5] > 0 else 1.0
            dist += occupancy_rate * 2.0

            # Absolute Capacity check (Hard skip if critical)
            if h[6] >= h[5]: 
                dist += 100.0 # Effectively skip full hospitals
        else:
            # For non-medical agencies, just standard keyword match (if any)
            if keywords and not any(k.lower() in h[1].lower() for k in keywords):
                dist += 2.0
                
        return dist

    best = min(agencies, key=weighted_score)
    d = haversine(lat, lng, best[2], best[3]) * 1.3
    eta = int((d/40)*60)

    # Assign nearest vehicle
    v_best = min(vehicles, key=lambda x: haversine(lat, lng, x[1], x[2]))

    # Update Database for record keeping
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    if agency_table == "hospitals":
        c.execute("UPDATE hospitals SET current_load = current_load + 1 WHERE id = ?", (best[0],))
    
    c.execute("INSERT INTO emergency_log (lat, lng, hospital, type) VALUES (?, ?, ?, ?)",
              (lat, lng, best[1], etype))
    conn.commit()
    # Calculate absolute geographic nearest for comparison
    nearest = min(agencies, key=lambda x: haversine(lat, lng, x[2], x[3]))
    nearest_d = haversine(lat, lng, nearest[2], nearest[3]) * 1.3
    nearest_eta = int((nearest_d/40)*60)
    conn.close()

    # Trigger Email Notification
    send_email_alert(
        f"🚨 {etype.upper()} ALERT: {agency_icon} DISPATCHED",
        f"""<div style='font-family:sans-serif; padding:20px; border:1px solid #fee2e2; border-radius:10px;'>
             <h2 style='color:#ef4444;'>Multi-Agency Priority Dispatch</h2>
             <p>A new <b>{etype.upper()}</b> incident was detected and dispatched by ResqAI.</p>
             <p>Assigned Agency: {best[1]}</p>
             <p>{subject_label}: {v_best[0]}</p>
             <p>ETA: {eta} mins</p>
            </div>"""
    )

    return jsonify({
        "ambulance": v_best[0],
        "ambulance_lat": v_best[1],
        "ambulance_lng": v_best[2],
        "hospital": best[1],
        "hospital_lat": best[2],
        "hospital_lng": best[3],
        "distance": round(d, 2),
        "eta": eta,
        "nearest_status": agency_table == "hospitals", # UI hint
        "nearest_hospital": nearest[1],
        "nearest_lat": nearest[2],
        "nearest_lng": nearest[3],
        "nearest_distance": round(nearest_d, 2),
        "nearest_eta": nearest_eta,
        "vehicle_type": agency_icon,
        "load": best[6] + 1 if agency_table == "hospitals" else 0,
        "capacity": best[5] if agency_table == "hospitals" else 0
    })

if __name__ == "__main__":
    app.run(debug=True)