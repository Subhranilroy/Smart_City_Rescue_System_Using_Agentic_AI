import sqlite3
import random

def generate_fire_trucks():
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    
    # Clear existing fire engines
    c.execute("DELETE FROM fire_engines")
    
    # Get all fire stations
    c.execute("SELECT id, name, lat, lng FROM fire_stations")
    stations = c.fetchall()
    
    truck_count = 1
    for station in stations:
        # User requested 10 trucks per station
        num_trucks = 10
        
        for i in range(num_trucks):
            # Generate random offset. ~0.02 degrees is ~2km.
            lat_offset = random.uniform(-0.02, 0.02)
            lng_offset = random.uniform(-0.02, 0.02)
            
            lat = station[2] + lat_offset
            lng = station[3] + lng_offset
            
            # Extract simple prefix for the Truck ID (e.g. KALP for Kalpana)
            name_parts = station[1].split()
            prefix = name_parts[0][:4].upper()
            truck_id = f"{prefix}-FIRE-{truck_count:03d}"
            
            c.execute("INSERT INTO fire_engines (id, lat, lng) VALUES (?, ?, ?)", (truck_id, lat, lng))
            truck_count += 1
            
    conn.commit()
    conn.close()
    print(f"Successfully generated {truck_count-1} dynamic fire trucks across {len(stations)} fire stations.")

if __name__ == "__main__":
    generate_fire_trucks()
