import sqlite3

def init_db():
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()

    # ---------------- HOSPITALS TABLE ----------------
    c.execute("""
    CREATE TABLE IF NOT EXISTS hospitals(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,
        lat REAL,
        lng REAL,
        status TEXT DEFAULT 'approved',
        capacity INTEGER DEFAULT 50,
        current_load INTEGER DEFAULT 0,
        specialties TEXT DEFAULT 'general'
    )
    """)

    # ---------------- AMBULANCES TABLE ----------------
    c.execute("""
    CREATE TABLE IF NOT EXISTS ambulances(
        id TEXT PRIMARY KEY,
        lat REAL,
        lng REAL
    )
    """)

    # ---------------- USERS TABLE ----------------
    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT,
        status TEXT
    )
    """)

    # ---------------- FIRE STATIONS TABLE ----------------
    c.execute("""
    CREATE TABLE IF NOT EXISTS fire_stations(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,
        lat REAL,
        lng REAL,
        status TEXT DEFAULT 'approved'
    )
    """)

    # ---------------- FIRE ENGINES TABLE ----------------
    c.execute("""
    CREATE TABLE IF NOT EXISTS fire_engines(
        id TEXT PRIMARY KEY,
        lat REAL,
        lng REAL
    )
    """)

    # ---------------- POLICE STATIONS TABLE ----------------
    c.execute("""
    CREATE TABLE IF NOT EXISTS police_stations(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,
        lat REAL,
        lng REAL,
        status TEXT DEFAULT 'approved'
    )
    """)

    # ---------------- POLICE CARS TABLE ----------------
    c.execute("""
    CREATE TABLE IF NOT EXISTS police_cars(
        id TEXT PRIMARY KEY,
        lat REAL,
        lng REAL
    )
    """)

    # ---------------- EMERGENCY LOG TABLE ----------------
    c.execute("""
    CREATE TABLE IF NOT EXISTS emergency_log(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        lat REAL,
        lng REAL,
        hospital TEXT,
        type TEXT,
        timestamp TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # ---------------- DEFAULT ADMIN ----------------
    c.execute("SELECT * FROM users WHERE username='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users (username,password,role,status) VALUES ('admin','admin123','admin','active')")

    # ---------------- SEED DATA: HOSPITALS (50+ Coverage) ----------------
    hospitals = [
        ("AIIMS Bhubaneswar", 20.231, 85.775, "cardiac,trauma,ventilator,toxicology,neurology,general"),
        ("KIMS Hospital", 20.352, 85.818, "cardiac,trauma,ventilator,toxicology,neurology,general"),
        ("SUM Ultimate Medicare", 20.295, 85.765, "cardiac,trauma,ventilator,toxicology,neurology,general"),
        ("Kalinga Hospital", 20.310, 85.815, "cardiac,trauma,ventilator,neurology,general"),
        ("Apollo Hospital", 20.291, 85.823, "cardiac,ventilator,neurology,general"),
        ("AMRI Hospital", 20.251, 85.801, "cardiac,neurology,ventilator,general"),
        ("Utkal Hospital", 20.312, 85.828, "cardiac,neurology,ventilator,general"),
        ("Sparsh Hospital", 20.298, 85.845, "trauma,ventilator,general"),
        ("SUM Hospital (Old)", 20.252, 85.776, "cardiac,trauma,toxicology,ventilator,general"),
        ("Capital Hospital", 20.264, 85.836, "trauma,general"),
        ("Hi-Tech Medical College", 20.295, 85.875, "trauma,ventilator,toxicology,general"),
        ("Sunshine Hospital", 20.325, 85.820, "trauma,general"),
        ("Neelachal Hospital", 20.285, 85.830, "cardiac,ventilator,general"),
        ("Vivekananda Hospital", 20.275, 85.842, "trauma,general"),
        ("Kar Hospital", 20.255, 85.835, "trauma,toxicology,general"),
        ("Jagannath Hospital", 20.345, 85.810, "general"),
        ("City Hospital", 20.305, 85.825, "general"),
        ("Care Hospital", 20.320, 85.833, "cardiac,ventilator,general"),
        ("Blue Wheel Hospital", 20.334, 85.816, "trauma,general"),
        ("Medcare Hospital", 20.348, 85.822, "trauma,general"),
        ("Health Village Hospital", 20.302, 85.808, "cardiac,neurology,general"),
        ("Maitri Hospital", 20.278, 85.842, "general"),
        ("ESI Hospital", 20.298, 85.811, "general,trauma"),
        ("Railway Hospital", 20.318, 85.865, "general"),
        ("Sital Hospital", 20.288, 85.848, "general"),
        ("Prativa Hospital", 20.248, 85.825, "general"),
        ("Lifeline Hospital", 20.262, 85.788, "trauma,general"),
        ("Kids Care Hospital", 20.291, 85.852, "general,ventilator"),
        ("Aastha Hospital", 20.305, 85.822, "general"),
        ("Shanti Memorial", 20.328, 85.835, "trauma,general"),
        ("Panda Curative", 20.332, 85.828, "general"),
        ("Siridi Sai Hospital", 20.355, 85.812, "general,trauma"),
        ("Sanjeevani Hospital", 20.272, 85.838, "general"),
        ("Aditya Care", 20.312, 85.818, "cardiac,general"),
        ("Hemalata Cancer", 20.292, 85.828, "toxicology,general"),
        ("KIDS Dental", 20.355, 85.815, "general"),
        ("LV Prasad Eye", 20.325, 85.815, "general"),
        ("ASG Eye Hospital", 20.308, 85.828, "general"),
        ("Patia PHC", 20.362, 85.828, "general"),
        ("Laxmisagar PHC", 20.272, 85.855, "general"),
        ("Nayapalli PHC", 20.302, 85.815, "general"),
        ("Ayush Hospital", 20.295, 85.838, "general,trauma"),
        ("Kar Clinic", 20.282, 85.845, "toxicology,general"),
        ("Global Health", 20.315, 85.832, "cardiac,general"),
        ("Sunshine (Vani Vihar)", 20.288, 85.855, "general"),
        ("Gagan Medical", 20.265, 85.838, "general"),
        ("Capital Clinic", 20.278, 85.832, "general"),
        ("Bhubaneswar Eye", 20.258, 85.842, "general")
    ]
    for name, lat, lng, specs in hospitals:
        c.execute("INSERT OR IGNORE INTO hospitals (name, lat, lng, status, specialties) VALUES (?, ?, ?, 'approved', ?)", (name, lat, lng, specs))
        # Update specialties if hospital already exists
        c.execute("UPDATE hospitals SET specialties = ? WHERE name = ?", (specs, name))

    # ---------------- SEED DATA: FIRE STATIONS ----------------
    fire_stations = [
        ("Kalpana Fire Station (HQ)", 20.258, 85.836),
        ("Chandrasekharpur Fire Station", 20.315, 85.815),
        ("Patia Fire Station", 20.358, 85.815),
        ("Khandagiri Fire Station", 20.268, 85.786),
        ("Rasulgarh Fire Station", 20.288, 85.860),
        ("Baramunda Fire Station", 20.279, 85.801),
        ("Secretariat Fire Station", 20.285, 85.828),
        ("Mancheswar Fire Station", 20.317, 85.862),
        ("Pahala Fire Station", 20.320, 85.912),
        ("Tamando Fire Station", 20.253, 85.748),
        ("Balianta Fire Station", 20.302, 85.895),
        ("Jatni Fire Station", 20.165, 85.705),
        ("Old Town Fire Station", 20.245, 85.828),
        ("Dumuduma Fire Station", 20.255, 85.785),
        ("Hanspal Fire Station", 20.295, 85.885),
        ("Uttara Fire Station", 20.188, 85.855),
        ("Khurda Fire HQ", 20.185, 85.625)
    ]
    for name, lat, lng in fire_stations:
        c.execute("INSERT OR IGNORE INTO fire_stations (name, lat, lng) VALUES (?, ?, ?)", (name, lat, lng))

    # ---------------- SEED DATA: POLICE STATIONS ----------------
    police_stations = [
        ("Infocity Police Station (KIIT/Patia)", 20.354, 85.817),
        ("Patia Police Station", 20.355, 85.825),
        ("Chandrasekharpur Police Station", 20.323, 85.815),
        ("Mancheswar Police Station", 20.312, 85.864),
        ("Nayapalli Police Station", 20.298, 85.816),
        ("Sahid Nagar Police Station", 20.283, 85.845),
        ("Kharavela Nagar Police Station", 20.280, 85.835),
        ("Laxmi Sagar Police Station", 20.275, 85.850),
        ("Capital Police Station", 20.273, 85.834),
        ("Khandagiri Police Station", 20.264, 85.783),
        ("Lingaraj Police Station", 20.243, 85.832),
        ("Airfield Police Station", 20.218, 85.815),
        ("Bharatpur Police Station", 20.282, 85.775),
        ("Dhauli Police Station", 20.192, 85.838),
        ("Balianta Police Station", 20.301, 85.892),
        ("Chandaka Police Station", 20.345, 85.755),
        ("Baramunda Police Station", 20.275, 85.795),
        ("Shree Vihar Police Station", 20.325, 85.818),
        ("Tamando Police Station", 20.255, 85.742),
        ("Khurda Road Police Station", 20.168, 85.712),
        ("Traffic Police Station (AG Square)", 20.278, 85.835),
        ("Cyber Police Station", 20.315, 85.825),
        ("Special Operations Group (SOG)", 20.322, 85.782),
        ("Commissionerate Police HQ", 20.285, 85.838),
        ("Mahila Police Station", 20.292, 85.845),
        ("Nandankanan Police Station", 20.395, 85.828),
        ("Bhubaneswar Railway PS", 20.275, 85.842),
        ("Economic Offences Wing (EOW)", 20.288, 85.832),
        ("Crime Branch (Unit V)", 20.272, 85.835),
        ("Vigilance Police Station", 20.268, 85.832),
        ("Traffic Police Station II", 20.265, 85.782),
        ("Airfield Security Unit", 20.222, 85.818),
        ("State PCR Control Room", 20.282, 85.836),
        ("OSAP 7th Battalion", 20.305, 85.812),
        ("Special Intelligence Unit", 20.278, 85.825),
        ("Capital Traffic Wing", 20.275, 85.832)
    ]
    for name, lat, lng in police_stations:
        c.execute("INSERT OR IGNORE INTO police_stations (name, lat, lng) VALUES (?, ?, ?)", (name, lat, lng))

    conn.commit()
    conn.close()

# ---------------- GET FUNCTIONS ----------------

def get_hospitals(status="approved"):
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    if status:
        c.execute("SELECT * FROM hospitals WHERE status=?", (status,))
    else:
        c.execute("SELECT * FROM hospitals")
    data = c.fetchall()
    conn.close()
    return data

def get_ambulances():
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("SELECT * FROM ambulances")
    data = c.fetchall()
    conn.close()
    return data

def get_fire_stations():
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("SELECT * FROM fire_stations")
    data = c.fetchall()
    conn.close()
    return data

def get_fire_engines():
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("SELECT * FROM fire_engines")
    data = c.fetchall()
    conn.close()
    return data

def get_police_stations():
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("SELECT * FROM police_stations")
    data = c.fetchall()
    conn.close()
    return data

def get_police_cars():
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    c.execute("SELECT * FROM police_cars")
    data = c.fetchall()
    conn.close()
    return data

if __name__ == "__main__":
    init_db()