import sqlite3

def migrate():
    conn = sqlite3.connect('rescue.db')
    c = conn.cursor()

    try:
        print("Migrating Hospitals...")
        c.execute("ALTER TABLE hospitals RENAME TO hospitals_old")
        c.execute("""
            CREATE TABLE hospitals(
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
        # Deduplicate by name while copying
        c.execute("""
            INSERT INTO hospitals (id, name, lat, lng, status, capacity, current_load, specialties) 
            SELECT id, name, lat, lng, status, capacity, current_load, specialties 
            FROM hospitals_old 
            GROUP BY name
        """)
        c.execute("DROP TABLE hospitals_old")

        conn.commit()
        print("Hospital migration complete.")
    except Exception as e:
        conn.rollback()
        print(f"Migration failed: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
