
import sqlite3
from pathlib import Path


# Database location
DATABASE_PATH = Path(__file__).resolve().parent / "internmatch.db"


# Connect to database
def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


# Create users table
def init_db():

    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            resume_filename TEXT,
            skills TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


# Find a user using email
def get_user_by_email(email):

    connection = get_db_connection()

    user = connection.execute(
        "SELECT * FROM users WHERE email = ?",
        (email,)
    ).fetchone()

    connection.close()

    return user


# Find a user using ID
def get_user_by_id(user_id):

    connection = get_db_connection()

    user = connection.execute(
        "SELECT * FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()

    connection.close()

    return user


# Register a new user
def create_user(name, email, password_hash):

    connection = get_db_connection()

    try:
        connection.execute(
            """
            INSERT INTO users (name, email, password_hash)
            VALUES (?, ?, ?)
            """,
            (name, email, password_hash)
        )

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()


# Save or update resume details
def update_user_resume(user_id, resume_filename, skills):

    connection = get_db_connection()

    connection.execute(
        """
        UPDATE users
        SET resume_filename = ?, skills = ?
        WHERE id = ?
        """,
        (resume_filename, skills, user_id)
    )

    connection.commit()
    connection.close()
