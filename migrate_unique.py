import sqlite3

def migrate():
    conn = sqlite3.connect('rescue.db')
    c = conn.cursor()

    try:
        # 1. Migrate Fire Stations
        print("Migrating Fire Stations...")
        c.execute("ALTER TABLE fire_stations RENAME TO fire_stations_old")
        c.execute("""
            CREATE TABLE fire_stations(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE,
                lat REAL,
                lng REAL,
                status TEXT DEFAULT 'approved'
            )
        """)
        c.execute("INSERT INTO fire_stations SELECT id, name, lat, lng, status FROM fire_stations_old GROUP BY name")
        c.execute("DROP TABLE fire_stations_old")

        # 2. Migrate Police Stations
        print("Migrating Police Stations...")
        c.execute("ALTER TABLE police_stations RENAME TO police_stations_old")
        c.execute("""
            CREATE TABLE police_stations(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE,
                lat REAL,
                lng REAL,
                status TEXT DEFAULT 'approved'
            )
        """)
        c.execute("INSERT INTO police_stations SELECT id, name, lat, lng, status FROM police_stations_old GROUP BY name")
        c.execute("DROP TABLE police_stations_old")

        conn.commit()
        print("Migration complete.")
    except Exception as e:
        conn.rollback()
        print(f"Migration failed: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
