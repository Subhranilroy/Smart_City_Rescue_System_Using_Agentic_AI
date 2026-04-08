import sqlite3
import random

def generate_police_cars():
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    
    # Clear existing police cars
    c.execute("DELETE FROM police_cars")
    
    # Get all police stations
    c.execute("SELECT id, name, lat, lng FROM police_stations")
    stations = c.fetchall()
    
    pcr_count = 1
    for station in stations:
        # User requested 6 cars per station
        num_cars = 6
        
        for i in range(num_cars):
            # Generate random offset. ~0.02 degrees is ~2km.
            lat_offset = random.uniform(-0.02, 0.02)
            lng_offset = random.uniform(-0.02, 0.02)
            
            lat = station[2] + lat_offset
            lng = station[3] + lng_offset
            
            # Extract simple prefix for the PCR ID (e.g. INFO for Infocity)
            name_parts = station[1].split()
            prefix = name_parts[0][:4].upper()
            car_id = f"{prefix}-PCR-{pcr_count:03d}"
            
            c.execute("INSERT INTO police_cars (id, lat, lng) VALUES (?, ?, ?)", (car_id, lat, lng))
            pcr_count += 1
            
    conn.commit()
    conn.close()
    print(f"Successfully generated {pcr_count-1} dynamic PCR vans across {len(stations)} police stations.")

if __name__ == "__main__":
    generate_police_cars()
