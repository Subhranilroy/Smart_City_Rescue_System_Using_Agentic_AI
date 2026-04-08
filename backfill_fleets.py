import sqlite3
import random

def backfill():
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()

    # 1. Backfill Fire Engines
    c.execute("SELECT id, name, lat, lng FROM fire_stations")
    stations = c.fetchall()
    for s_id, name, lat, lng in stations:
        # Check if this station prefix already has enough vehicles
        prefix = name.split()[0][:4].upper()
        c.execute("SELECT COUNT(*) FROM fire_engines WHERE id LIKE ?", (f"{prefix}%",))
        count = c.fetchone()[0]
        if count < 5:
            num = random.randint(6, 10)
            print(f"Generating {num} fire engines for {name}...")
            for i in range(num):
                lat_off, lng_off = random.uniform(-0.02, 0.02), random.uniform(-0.02, 0.02)
                v_id = f"{prefix}-FIRE-{random.randint(100, 999)}"
                c.execute("INSERT OR IGNORE INTO fire_engines (id, lat, lng) VALUES (?, ?, ?)", 
                          (v_id, float(lat) + lat_off, float(lng) + lng_off))

    # 2. Backfill Police Cars
    c.execute("SELECT id, name, lat, lng FROM police_stations")
    junctions = c.fetchall()
    for j_id, name, lat, lng in junctions:
        prefix = name.split()[0][:4].upper()
        c.execute("SELECT COUNT(*) FROM police_cars WHERE id LIKE ?", (f"{prefix}%",))
        count = c.fetchone()[0]
        if count < 5:
            num = random.randint(8, 12)
            print(f"Generating {num} police cars for {name}...")
            for i in range(num):
                lat_off, lng_off = random.uniform(-0.04, 0.04), random.uniform(-0.04, 0.04)
                v_id = f"{prefix}-POLICE-{random.randint(100, 999)}"
                c.execute("INSERT OR IGNORE INTO police_cars (id, lat, lng) VALUES (?, ?, ?)", 
                          (v_id, float(lat) + lat_off, float(lng) + lng_off))

    # 3. Backfill Ambulances
    c.execute("SELECT id, name, lat, lng FROM hospitals WHERE status='approved'")
    hospitals = c.fetchall()
    for h_id, name, lat, lng in hospitals:
        prefix = name.split()[0][:4].upper()
        c.execute("SELECT COUNT(*) FROM ambulances WHERE id LIKE ?", (f"{prefix}%",))
        count = c.fetchone()[0]
        if count < 5:
            num = random.randint(6, 10)
            print(f"Generating {num} ambulances for {name}...")
            for i in range(num):
                lat_off, lng_off = random.uniform(-0.03, 0.03), random.uniform(-0.03, 0.03)
                v_id = f"{prefix}-AMB-{random.randint(100, 999)}"
                c.execute("INSERT OR IGNORE INTO ambulances (id, lat, lng) VALUES (?, ?, ?)", 
                          (v_id, float(lat) + lat_off, float(lng) + lng_off))

    conn.commit()
    conn.close()
    print("Backfill complete.")

if __name__ == "__main__":
    backfill()
