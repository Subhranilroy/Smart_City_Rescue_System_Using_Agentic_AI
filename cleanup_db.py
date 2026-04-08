import sqlite3

def cleanup():
    conn = sqlite3.connect('rescue.db')
    c = conn.cursor()

    print("Cleaning up Fire Stations...")
    # Deduplicate Fire Stations by Name
    c.execute("""
        DELETE FROM fire_stations 
        WHERE id NOT IN (
            SELECT MIN(id) 
            FROM fire_stations 
            GROUP BY name
        )
    """)
    removed_fs = c.rowcount
    print(f"Removed {removed_fs} duplicate fire stations.")

    print("Cleaning up Police Stations...")
    # Deduplicate Police Stations by Name
    c.execute("""
        DELETE FROM police_stations 
        WHERE id NOT IN (
            SELECT MIN(id) 
            FROM police_stations 
            GROUP BY name
        )
    """)
    removed_ps = c.rowcount
    print(f"Removed {removed_ps} duplicate police stations.")

    # Optional: Re-run counts
    c.execute("SELECT count(*) FROM fire_stations")
    f_stations = c.fetchone()[0]
    c.execute("SELECT count(*) FROM police_stations")
    p_stations = c.fetchone()[0]
    
    print(f"Remaining Fire Stations: {f_stations}")
    print(f"Remaining Police Stations: {p_stations}")

    conn.commit()
    conn.close()
    print("Cleanup complete.")

if __name__ == "__main__":
    cleanup()
