import sqlite3

def migrate():
    conn = sqlite3.connect("rescue.db")
    c = conn.cursor()
    
    # Check if capacity column exists
    c.execute("PRAGMA table_info(hospitals)")
    columns = [col[1] for col in c.fetchall()]
    
    if "capacity" not in columns:
        print("Adding capacity column...")
        c.execute("ALTER TABLE hospitals ADD COLUMN capacity INTEGER DEFAULT 50")
    
    if "current_load" not in columns:
        print("Adding current_load column...")
        c.execute("ALTER TABLE hospitals ADD COLUMN current_load INTEGER DEFAULT 0")
        
    # Seed some random data for current_load
    import random
    c.execute("SELECT id, capacity FROM hospitals")
    hosps = c.fetchall()
    for h in hosps:
        load = random.randint(0, h[1])
        c.execute("UPDATE hospitals SET current_load = ? WHERE id = ?", (load, h[0]))
        
    conn.commit()
    conn.close()
    print("Migration complete!")

if __name__ == "__main__":
    migrate()
