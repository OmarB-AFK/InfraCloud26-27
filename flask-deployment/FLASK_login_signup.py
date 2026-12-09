import datetime
import hashlib
import hmac
import os
import sqlite3

from flask import Flask, render_template, request

app = Flask(__name__)
DB_NAME = "accounts.db"
ITERATIONS = 100000


def get_db():
    return sqlite3.connect(DB_NAME)


def init_db():
    db = get_db()
    db.execute("""
        CREATE TABLE IF NOT EXISTS USERS (
            USERNAME TEXT PRIMARY KEY,
            PASSWORD TEXT NOT NULL,
            ACCOUNT_CREATED TEXT NOT NULL,
            LAST_LOGIN TEXT,
            NUM_LOGINS INTEGER NOT NULL DEFAULT 0
        )
    """)
    db.commit()
    db.close()


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def hash_password(password, salt=None):
    """Geeft 'salt$hash' terug, beide in hex."""
    if salt is None:
        salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return salt.hex() + "$" + digest.hex()


def check_password(password, stored):
    salt_hex = stored.split("$")[0]
    new = hash_password(password, bytes.fromhex(salt_hex))
    return hmac.compare_digest(new, stored)


@app.route("/")
def home():
    return ('<h1>Login application</h1>'
            '<a href="/signup">Create account</a><br>'
            '<a href="/login">Login</a><br>'
            '<a href="/password">Change password</a>')


# ---------- Account creation ----------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "GET":
        return render_template("signup.html")

    username = request.form.get("username")
    password = request.form.get("password")
    if not username or not password:
        return "Missing username or password\n", 400

    db = get_db()
    try:
        db.execute(
            "INSERT INTO USERS (USERNAME, PASSWORD, ACCOUNT_CREATED, LAST_LOGIN, NUM_LOGINS) "
            "VALUES (?, ?, ?, NULL, 0)",
            (username, hash_password(password), now()),
        )
        db.commit()
        return "Account created\n", 201
    except sqlite3.IntegrityError:
        return "Username already exists\n", 409
    finally:
        db.close()


# ---------- Login ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    username = request.form.get("username")
    password = request.form.get("password")
    if not username or not password:
        return "Missing username or password\n", 400

    db = get_db()
    row = db.execute(
        "SELECT PASSWORD, LAST_LOGIN, NUM_LOGINS FROM USERS WHERE USERNAME = ?",
        (username,),
    ).fetchone()

    if row is None or not check_password(password, row[0]):
        db.close()
        return "Invalid username or password\n", 401

    db.execute(
        "UPDATE USERS SET LAST_LOGIN = ?, NUM_LOGINS = NUM_LOGINS + 1 WHERE USERNAME = ?",
        (now(), username),
    )
    db.commit()
    db.close()
    return "Login successful. Login number %d. Previous login: %s\n" % (row[2] + 1, row[1] or "never")


# ---------- Password update ----------
@app.route("/password", methods=["GET", "POST"])
def change_password():
    if request.method == "GET":
        return render_template("password.html")

    username = request.form.get("username")
    old_password = request.form.get("old_password")
    new_password = request.form.get("new_password")
    if not username or not old_password or not new_password:
        return "Missing fields\n", 400

    db = get_db()
    row = db.execute("SELECT PASSWORD FROM USERS WHERE USERNAME = ?", (username,)).fetchone()

    if row is None or not check_password(old_password, row[0]):
        db.close()
        return "Invalid username or password\n", 401

    db.execute("UPDATE USERS SET PASSWORD = ? WHERE USERNAME = ?",
               (hash_password(new_password), username))
    db.commit()
    db.close()
    return "Password updated\n"


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5556, ssl_context="adhoc")