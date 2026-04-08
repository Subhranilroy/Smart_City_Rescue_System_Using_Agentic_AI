import sqlite3
import random

def generate_ambulances():
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    
    # Clear existing ambulances
    c.execute("DELETE FROM ambulances")
    
    # Get all approved hospitals
    c.execute("SELECT id, name, lat, lng FROM hospitals WHERE status='approved'")
    hospitals = c.fetchall()
    
    ambulance_count = 1
    for hosp in hospitals:
        num_ambulances = random.randint(6, 10)
        
        for i in range(num_ambulances):
            # Generate random offset. ~0.02 degrees is ~2km.
            lat_offset = random.uniform(-0.03, 0.03)
            lng_offset = random.uniform(-0.03, 0.03)
            
            lat = hosp[2] + lat_offset
            lng = hosp[3] + lng_offset
            
            # Extract simple prefix for the ambulance ID
            hosp_prefix = hosp[1].split()[0][:4].upper()
            amb_id = f"{hosp_prefix}-AMB-{ambulance_count:03d}"
            
            c.execute("INSERT INTO ambulances (id, lat, lng) VALUES (?, ?, ?)", (amb_id, lat, lng))
            ambulance_count += 1
            
    conn.commit()
    conn.close()
    print(f"Successfully generated {ambulance_count-1} dynamic ambulances across {len(hospitals)} hospitals.")

if __name__ == "__main__":
    generate_ambulances()
