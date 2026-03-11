import sqlite3

# Path to your database
db_path = "data/bike_sharing.db"

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # Adding the missing 'yr' column
    cursor.execute("ALTER TABLE daily_inputs ADD COLUMN yr INTEGER DEFAULT 0")
    conn.commit()
    print("Column 'yr' added successfully!")
except sqlite3.OperationalError:
    print("Column 'yr' already exists or table not found.")

conn.close()