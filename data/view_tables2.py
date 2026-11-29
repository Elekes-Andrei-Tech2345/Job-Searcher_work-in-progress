import sqlite3
import os

# FORCE the absolute path to the main automation database file
DB_PATH = r"C:\job-automation\data\jobs.db"

print(f"DEBUG: Checking file presence at: {DB_PATH}")
if not os.path.exists(DB_PATH):
    print("❌ CRITICAL ERROR: The database file does not exist at this absolute path!")
    print("You are viewing a completely separate or empty directory context.")
else:
    print(f"✅ Database file verified. Size: {os.path.getsize(DB_PATH)} bytes.")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Get all table names dynamically
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
tables = [row[0] for row in cursor.fetchall()]

print("\n" + "="*80)
print("              Active Job Automation Database Summary             ")
print("="*80)

for table_name in tables:
    print(f"\n[TABLE] {table_name.upper()}")
    print("-" * 80)
    
    # Extract the columns directly from the active schema to prove they exist
    cursor.execute(f"PRAGMA table_info({table_name});")
    columns = [col[1] for col in cursor.fetchall()]
    print("Active Columns in Schema:", " | ".join(columns))
    print("-" * 80)
    
    # Fetch rows
    cursor.execute(f"SELECT * FROM {table_name};")
    rows = cursor.fetchall()
    
    if not rows:
        print("  (No records found in this table)")
    else:
        print(f"Found {len(rows)} record(s):")
        for row in rows:
            print("  Row Data ->", row)
    print("=" * 80)

conn.close()
