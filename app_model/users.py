"""
users.py - Week 10: password handling and user SQL.
"""

import sqlite3

import bcrypt


def generate_hash(password):
    """Turn a password into a bcrypt hash returned as text."""
    byte_password = password.encode("utf-8")
    return bcrypt.hashpw(byte_password, bcrypt.gensalt()).decode("utf-8")


def is_valid_hash(password, hashed):
    """Return True if the password matches the stored hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def add_user(conn, username, password_hash, role="user"):
    """Insert one user."""
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, role),
    )
    conn.commit()


def get_user(conn, username):
    """Return one user tuple, or None."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    return cur.fetchone()


def get_all_users(conn):
    """Return every user."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users")
    return cur.fetchall()


def update_role(conn, username, new_role):
    """Update one user's role."""
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET role = ? WHERE username = ?",
        (new_role, username),
    )
    conn.commit()


def delete_user(conn, username):
    """Delete one user."""
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username = ?", (username,))
    conn.commit()


def register_user(conn, username, password):
    """Add a new user and return (success, message)."""
    username = username.strip()
    if username == "":
        return False, "Username cannot be empty."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    try:
        add_user(conn, username, generate_hash(password))
    except sqlite3.IntegrityError:
        return False, "That username is already taken."
    return True, "Registered. You can log in now."


def login_user(conn, username, password):
    """Check a username and password."""
    user = get_user(conn, username.strip())
    if user is not None and is_valid_hash(password, user[2]):
        return True, "Welcome back!"
    return False, "Wrong username or password."


def migrate_users_file(conn, path):
    """Copy users.txt records into the database."""
    if not path.exists():
        return 0

    added = 0
    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line or "," not in line:
                continue
            name, password_hash = line.split(",", 1)
            if get_user(conn, name) is None:
                add_user(conn, name, password_hash)
                added += 1
    return added
