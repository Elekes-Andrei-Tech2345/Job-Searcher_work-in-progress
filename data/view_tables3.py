import sqlite3
import os

DB_PATH = r"C:\job-automation\data\jobs.db"

conn = sqlite3.connect(DB_PATH)
# Use row_factory so we can target columns by their exact names instead of numbers
conn.row_factory = sqlite3.Row 
cursor = conn.cursor()

# Get all user tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
tables = [row['name'] for row in cursor.fetchall()]

print("\n" + "="*70)
print("                           COMPLETE AUTOMATION DATA OVERVIEW")
print("="*70)

for table_name in tables:
    print(f"\n[TABLE] {table_name.upper()}")
    print("-" * 70)
    
    cursor.execute(f"SELECT * FROM {table_name};")
    rows = cursor.fetchall()
    
    if not rows:
        print("  (No records found in this table)")
    else:
        if table_name == 'jobs':
            # Format headers to guarantee Company and Websites show up
            print(f"{'ID':<4} | {'COMPANY':<22} | {'JOB TITLE':<25} | {'STATUS':<10} | {'OFFICIAL WEBSITE'}")
            print("-" * 70)
            for row in rows:
                job_id = row['job_id']
                # Safeguard if fields are missing text strings
                company = row['company'][:20] if row['company'] else "N/A"
                title = row['title'][:23] if row['title'] else "N/A"
                status = row['resolver_status'] if row['resolver_status'] else "pending"
                website = row['website'] if row['website'] else "[EMPTY]"
                
                print(f"{job_id:<4} | {company:<22} | {title:<25} | {status:<10} | {website}")
        else:
            # Fallback for queue tracking tables
            columns = rows[0].keys()
            print("Columns:", " | ".join(columns))
            print("-" * 70)
            for row in rows:
                print("Row Data ->", [row[c] for c in columns])
    print("=" * 70)

conn.close()
