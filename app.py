from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# DATABASE CREATE
connection = sqlite3.connect("database.db")
cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    phone TEXT
)
""")

connection.commit()
connection.close()


# ======================
# PAGES
# ======================

@app.route("/", methods=["GET"])
def register_page():
    return render_template("register.html")


@app.route("/login", methods=["GET"])
def login_page():
    return render_template("login.html")


@app.route("/home", methods=["GET"])
def home_page():
    return render_template("home.html")


# ======================
# REGISTER API
# ======================

@app.route("/register", methods=["POST"])
def register():

    reqdata = request.get_json()

    name = reqdata.get("name")
    username = reqdata.get("username")
    email = reqdata.get("email")
    password = reqdata.get("password")
    phone = reqdata.get("phone")

    # VALIDATION

    if not name or not name.strip():
        return jsonify({
            "status": "error",
            "message": "Name Required"
        })

    if not username or not username.strip():
        return jsonify({
            "status": "error",
            "message": "Username Required"
        })

    if not email or not email.strip():
        return jsonify({
            "status": "error",
            "message": "Email Required"
        })

    if not password or not password.strip():
        return jsonify({
            "status": "error",
            "message": "Password Required"
        })

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    # USERNAME CHECK

    cursor.execute(
        "SELECT * FROM users WHERE username=?",
        (username,)
    )

    user = cursor.fetchone()

    if user:
        connection.close()

        return jsonify({
            "status": "error",
            "message": "Username already exists"
        })

    # EMAIL CHECK

    cursor.execute(
        "SELECT * FROM users WHERE email=?",
        (email,)
    )

    existing_email = cursor.fetchone()

    if existing_email:
        connection.close()

        return jsonify({
            "status": "error",
            "message": "Email already exists"
        })

    hashed_password = generate_password_hash(password)

    # INSERT USER

    cursor.execute("""
    INSERT INTO users
    (name, username, email, password, phone)
    VALUES (?, ?, ?, ?, ?)
    """,
    (
        name,
        username,
        email,
        hashed_password,
        phone
    ))

    connection.commit()
    connection.close()

    if len(password) < 8:
        return jsonify({
            "status":"error",
            "message":"Password must be at least 8 characters"
        })

    if "@" not in email:
        return jsonify({
            "status":"error",
            "message":"Invalid Email"
        })

    return jsonify({
        "status": "success",
        "message": "Registration Successful"
    })


# ======================
# LOGIN API
# ======================

@app.route("/login", methods=["POST"])
def login():

    reqdata = request.get_json()

    username = reqdata.get("username")
    email = reqdata.get("email")
    password = reqdata.get("password")

    if not username or not email or not password:
        return jsonify({
            "status": "error",
            "message": "Please fill all fields"
        })

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    cursor.execute("""
    SELECT *
    FROM users
    WHERE username=?
    AND email=?
    """,
    (
        username,
        email,
    ))

    user = cursor.fetchone()

    connection.close()

    if not user:
        return jsonify({
            "status":"error",
            "message":"Invalid username or email"
        })

    # TEMP ADMIN CHECK

    if email == "admin@gmail.com":
        return jsonify({
            "status": "success",
            "role": "admin"
        })
    
    stored_hash = user[4]

    if not check_password_hash(stored_hash, password):
        return jsonify({
            "status":"error",
            "message":"Wrong Password"
        })


    return jsonify({
        "status": "success",
        "role": "user"
    })


# ======================
# RUN
# ======================

if __name__ == "__main__":
    app.run(debug=True)