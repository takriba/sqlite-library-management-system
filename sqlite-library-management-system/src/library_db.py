import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "library.db"


def connect():
    return sqlite3.connect(DB_PATH)


def setup(conn):
    cur = conn.cursor()
    cur.executescript("""
    DROP TABLE IF EXISTS loans;
    DROP TABLE IF EXISTS books;
    DROP TABLE IF EXISTS members;

    CREATE TABLE books (
        book_id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        author TEXT NOT NULL,
        available INTEGER DEFAULT 1
    );

    CREATE TABLE members (
        member_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL
    );

    CREATE TABLE loans (
        loan_id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER NOT NULL,
        member_id INTEGER NOT NULL,
        loan_date TEXT DEFAULT CURRENT_DATE,
        return_date TEXT,
        FOREIGN KEY(book_id) REFERENCES books(book_id),
        FOREIGN KEY(member_id) REFERENCES members(member_id)
    );
    """)
    cur.executemany("INSERT INTO books(title, author) VALUES (?, ?)", [
        ("Introduction to Algorithms", "Cormen"),
        ("Database System Concepts", "Silberschatz"),
        ("Computer Networks", "Tanenbaum"),
    ])
    cur.executemany("INSERT INTO members(name, email) VALUES (?, ?)", [
        ("Tafy", "tafy@example.com"),
        ("Ayesha", "ayesha@example.com"),
    ])
    conn.commit()


def borrow_book(conn, book_id, member_id):
    cur = conn.cursor()
    cur.execute("SELECT available FROM books WHERE book_id=?", (book_id,))
    row = cur.fetchone()
    if not row:
        print("Book not found")
        return
    if row[0] == 0:
        print("Book is already borrowed")
        return
    cur.execute("INSERT INTO loans(book_id, member_id) VALUES (?, ?)", (book_id, member_id))
    cur.execute("UPDATE books SET available=0 WHERE book_id=?", (book_id,))
    conn.commit()
    print("Book borrowed successfully")


def show_active_loans(conn):
    cur = conn.cursor()
    cur.execute("""
    SELECT loans.loan_id, books.title, members.name, loans.loan_date
    FROM loans
    JOIN books ON loans.book_id = books.book_id
    JOIN members ON loans.member_id = members.member_id
    WHERE loans.return_date IS NULL
    """)
    for row in cur.fetchall():
        print(row)


if __name__ == "__main__":
    with connect() as conn:
        setup(conn)
        borrow_book(conn, book_id=1, member_id=1)
        print("\nActive loans:")
        show_active_loans(conn)
        print(f"\nDatabase created at: {DB_PATH}")
