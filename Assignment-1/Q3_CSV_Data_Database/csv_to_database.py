import csv
import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

CSV_FILE = BASE_DIR / "users.csv"
DB_FILE = BASE_DIR / "users.db"

try:
    
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
    """)

    
    with CSV_FILE.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        
        if not reader.fieldnames or not {"name", "email"}.issubset(reader.fieldnames):
            raise ValueError("CSV must contain name and email columns.")

        inserted_count = 0

        
        for row in reader:
            name = (row.get("name") or "").strip()
            email = (row.get("email") or "").strip()

            if not name or not email:
                continue

            cursor.execute(
                """
                INSERT OR IGNORE INTO users (name, email)
                VALUES (?, ?)
                """,
                (name, email)
            )

            inserted_count += cursor.rowcount

    conn.commit()

    print("CSV data imported successfully!")
    print("New records inserted:", inserted_count)

    
    cursor.execute("SELECT * FROM users")
    records = cursor.fetchall()

    print("\nUsers stored in database:")
    for record in records:
        print(record)

except FileNotFoundError:
    print("Error: users.csv file not found.")

except (sqlite3.Error, ValueError) as error:
    print("Error:", error)

finally:
    if "conn" in locals():
        conn.close()