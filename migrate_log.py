import sqlite3

def migrate():
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    
    # Check current columns
    c.execute("PRAGMA table_info(emergency_log)")
    columns = [col[1] for col in c.fetchall()]
    
    if "hospital" not in columns:
        print("Adding hospital column...")
        c.execute("ALTER TABLE emergency_log ADD COLUMN hospital TEXT")
    
    if "type" not in columns:
        print("Adding type column...")
        c.execute("ALTER TABLE emergency_log ADD COLUMN type TEXT")
        
    conn.commit()
    conn.close()
    print("Migration of emergency_log complete!")

if __name__ == "__main__":
    migrate()
