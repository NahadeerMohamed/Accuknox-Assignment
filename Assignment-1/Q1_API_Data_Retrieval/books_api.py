import requests
import sqlite3
import time

conn = sqlite3.connect("books.db")
cursor = conn.cursor()

try:
    # Create books table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT,
            publication_year INTEGER,
            UNIQUE(title, author, publication_year)
        )
    """)

    # Prevent duplicate records, including NULL publication years
    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_books_unique
        ON books (title, author, COALESCE(publication_year, -1))
    """)

    conn.commit()

    print("Books table created successfully!")

    api_url = "https://openlibrary.org/search.json?q=subject:fiction&fields=title,author_name,first_publish_year&limit=10"

    # API request with retry mechanism
    for attempt in range(3):
        try:
            response = requests.get(
                api_url,
                timeout=30,
                headers={"User-Agent": "AccuKnoxAssignment/1.0"}
            )
            response.raise_for_status()
            break

        except requests.exceptions.RequestException as e:
            print(f"Attempt {attempt + 1} failed: {e}")

            if attempt == 2:
                raise

            time.sleep(3)

    print("API Status Code:", response.status_code)

    data = response.json()
    books = data["docs"]

    print("Books fetched:", len(books))

    # Insert books into database
    for book in books:
        title = book.get("title", "Unknown")
        authors = ", ".join(book.get("author_name", ["Unknown"]))
        year = book.get("first_publish_year") or None

        cursor.execute(
            """INSERT OR IGNORE INTO books
               (title, author, publication_year)
               VALUES (?, ?, ?)""",
            (title, authors, year)
        )

    conn.commit()

    print("Books inserted successfully!")

    # Retrieve stored books
    cursor.execute("SELECT * FROM books")
    records = cursor.fetchall()

    print("\nBooks stored in database:")
    print("Total books:", len(records))

    for record in records:
        print(record)

except requests.exceptions.RequestException as e:
    print("API connection error:", e)

except sqlite3.Error as e:
    print("Database error:", e)

finally:
    conn.close()