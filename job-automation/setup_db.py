import sqlite3
import os

db_dir = r"C:\job-automation\data"
db_path = os.path.join(db_dir, "jobs.db")

# Securely confirm folder path hierarchy exists
if not os.path.exists(db_dir):
    os.makedirs(db_dir)
    print(f"Created folder: '{db_dir}'")

print(f"Connecting to absolute database destination: {db_path}")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Read and execute your modified schema layout text file
schema_path = r"C:\job-automation\schemaV2.sql"
with open(schema_path, "r", encoding="utf-8") as f:
    schema = f.read()
    cursor.executescript(schema)

conn.commit()
conn.close()

print("✅ Database cleanly initialized from master schema layout structure!")
