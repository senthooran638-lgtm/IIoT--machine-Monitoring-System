import sqlite3

connection = sqlite3.connect("machine_data.db")

cursor = connection.cursor()

# Create telemetry table if it does not exist
cursor.execute("""
CREATE TABLE IF NOT EXISTS machine_telemetry (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    machine_status TEXT,
    cycle_count INTEGER,
    temperature REAL,
    timestamp TEXT
)
""")

# Check whether sent_status column exists
cursor.execute("PRAGMA table_info(machine_telemetry)")

columns = [column[1] for column in cursor.fetchall()]

# Add sent_status without deleting existing records
if "sent_status" not in columns:

    cursor.execute("""
    ALTER TABLE machine_telemetry
    ADD COLUMN sent_status INTEGER DEFAULT 0
    """)

    print("sent_status column added successfully!")

else:

    print("sent_status column already exists!")

connection.commit()

print("Database updated successfully!")

connection.close()