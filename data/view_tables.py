import sqlite3

# Connect using the absolute path we established
conn = sqlite3.connect(r'C:\job-automation\data\jobs.db')
cursor = conn.cursor()

# Get all table names
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
tables = [row[0] for row in cursor.fetchall()]

print("\n" + "="*70)
print("              Active Job Automation Database Summary             ")
print("="*70)

for table_name in tables:
    print(f"\n[TABLE] {table_name.upper()}")
    print("-" * 70)
    
    # Get columns
    cursor.execute(f"PRAGMA table_info({table_name});")
    columns = [col[1] for col in cursor.fetchall()]
    
    # Fetch rows
    cursor.execute(f"SELECT * FROM {table_name};")
    rows = cursor.fetchall()
    
    if not rows:
        print("  (No records found in this table)")
    else:
        # If it's the jobs table, let's pretty-print the critical columns
        if table_name == 'jobs':
            print(f"{'ID':<4} | {'JOB TITLE':<35} | {'STATUS':<10}")
            print("-" * 70)
            for row in rows:
                # row[0] is job_id, row[1] is title, row[7] is resolver_status
                job_id = row[0]
                title = row[1][:33] + "..." if len(row[1]) > 33 else row[1]
                status = row[7] if row[7] else "pending"
                print(f"{job_id:<4} | {title:<35} | {status:<10}")
        else:
            # Fallback for other tables
            print("Columns:", " | ".join(columns))
            for row in rows:
                print("Row:", row)
    print("=" * 70)

conn.close()
