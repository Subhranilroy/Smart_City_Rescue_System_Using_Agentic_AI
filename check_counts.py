import sqlite3

def check():
    conn = sqlite3.connect('rescue.db')
    c = conn.cursor()
    
    c.execute("SELECT count(*) FROM fire_stations")
    f_stations = c.fetchone()[0]
    
    c.execute("SELECT count(*) FROM fire_engines")
    f_engines = c.fetchone()[0]
    
    c.execute("SELECT count(*) FROM hospitals WHERE status='approved'")
    h_approved = c.fetchone()[0]
    
    c.execute("SELECT count(*) FROM ambulances")
    ambulances = c.fetchone()[0]
    
    print(f"Fire Stations: {f_stations}")
    print(f"Fire Engines: {f_engines}")
    print(f"Hospitals (Approved): {h_approved}")
    print(f"Ambulances: {ambulances}")
    
    conn.close()

if __name__ == "__main__":
    check()
