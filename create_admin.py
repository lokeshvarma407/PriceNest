"""Create an admin account (or promote an existing one). Run: python create_admin.py"""
from getpass import getpass

from werkzeug.security import generate_password_hash

from config import Config
from database.db import connect
from database.seed import seed

seed(Config.DATABASE_PATH)
name = input("Name: ").strip()
email = input("Email: ").strip().lower()
password = getpass("Password (8+ characters, hidden while typing): ")
if not name or "@" not in email or len(password) < 8:
    raise SystemExit("Name, a valid email and a password of 8+ characters are required.")
conn = connect(Config.DATABASE_PATH)
conn.execute(
    "INSERT INTO users (name, email, password_hash, role) VALUES (?,?,?,'admin') "
    "ON CONFLICT(email) DO UPDATE SET name=excluded.name, "
    "password_hash=excluded.password_hash, role='admin'",
    (name, email, generate_password_hash(password)))
conn.commit()
print("Admin account ready. Log in at http://127.0.0.1:5000/login")
