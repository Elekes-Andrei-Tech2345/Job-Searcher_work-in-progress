import sqlite3
import os

def migrate_and_patch_database():
    db_path = r"C:\job-automation\data\jobs.db"
    
    if not os.path.exists(db_path):
        print(f"❌ [CRITICAL] Could not find the database file at: {db_path}")
        print("Please run setup_db.py first to initialize your baseline tables!")
        return

    print(f"🔄 Connecting to target database: {db_path}")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 1. Ensure the permanent dictionary mapping table exists
    try:
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS company_domain_registry (
                company_name TEXT PRIMARY KEY,
                verified_website TEXT,
                last_checked TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        print("✅ [REGISTRY CHECK] 'company_domain_registry' table verified/created.")
    except Exception as e:
        print(f"❌ Error creating registry table: {e}")

    # 2. Inject missing columns into the existing JOBS schema
    # We add columns one by one using safe error tracking blocks
    columns_to_add = {
        "url": "TEXT",
        "website": "TEXT",
        "resolver_status": "TEXT DEFAULT 'pending'"
    }
    
    for column_name, data_type in columns_to_add.items():
        try:
            print(f"🔧 Attempting to inject field '{column_name}' into 'jobs' table...")
            cursor.execute(f"ALTER TABLE jobs ADD COLUMN {column_name} {data_type};")
            conn.commit()
            print(f"   🎉 Success: '{column_name}' column permanently appended.")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e).lower() or "already exists" in str(e).lower():
                print(f"   ℹ️ Column '{column_name}' already exists in schema. Skipping injection safely.")
            else:
                print(f"   ❌ Operational mapping issue: {e}")
        except Exception as e:
            print(f"   ❌ Unexpected migration failure on column '{column_name}': {e}")

    # 3. Final verification print out
    print("\n📋 Checking complete updated schema structure for table [JOBS]:")
    try:
        cursor.execute("PRAGMA table_info(jobs);")
        fields = cursor.fetchall()
        for field in fields:
            print(f"   -> Column ID {field[0]}: Name='{field[1]}', Type='{field[2]}'")
    except Exception as e:
        print(f"❌ Error reading final schema info: {e}")
        
    conn.close()
    print("\n🏁 Database migration process complete! Run your scraper now.")

if __name__ == "__main__":
    migrate_and_patch_database()
