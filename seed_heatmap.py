import sqlite3
import random

conn = sqlite3.connect("rescue.db")
c = conn.cursor()

# Clear old data
c.execute("DELETE FROM emergency_log")

# Hot zones - high-density emergency areas in Bhubaneswar
hotspots = [
    {"name": "Bhubaneswar Railway Station", "lat": 20.2631, "lng": 85.8340, "weight": 40},
    {"name": "NH-16 Flyover (High accident zone)", "lat": 20.2961, "lng": 85.8245, "weight": 35},
    {"name": "AIIMS Bhubaneswar vicinity", "lat": 20.2700, "lng": 85.7800, "weight": 30},
    {"name": "Laxmi Sagar Area", "lat": 20.2500, "lng": 85.8400, "weight": 25},
    {"name": "Khandagiri Crossroads", "lat": 20.2530, "lng": 85.7770, "weight": 20},
    {"name": "Infocity Square (IT hub)", "lat": 20.3340, "lng": 85.8193, "weight": 15},
    {"name": "Vani Vihar", "lat": 20.2980, "lng": 85.8167, "weight": 18},
    {"name": "Unit 4 Market", "lat": 20.2780, "lng": 85.8380, "weight": 22},
    {"name": "CRP Square", "lat": 20.3041, "lng": 85.8193, "weight": 28},
    {"name": "Patia (Tech hub)",  "lat": 20.3500, "lng": 85.8050, "weight": 12},
]

total = 0
for spot in hotspots:
    count = spot["weight"]
    for _ in range(count):
        # Scatter within ~500m radius around each hotspot
        lat = spot["lat"] + random.uniform(-0.006, 0.006)
        lng = spot["lng"] + random.uniform(-0.006, 0.006)
        c.execute("INSERT INTO emergency_log (lat, lng) VALUES (?, ?)", (lat, lng))
        total += 1

conn.commit()
conn.close()

print(f"Seeded {total} emergency events across {len(hotspots)} hotspot zones in Bhubaneswar.")
print("Hottest zones:")
for s in sorted(hotspots, key=lambda x: -x["weight"])[:3]:
    print(f"  >> {s['name']} - {s['weight']} incidents")
