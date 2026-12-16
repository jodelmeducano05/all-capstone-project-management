import os
import re
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
CORS(app)

# ---------- DATABASE CONNECTION - RAILWAY READY ----------
def get_db():
    # Support both DATABASE_URL and MYSQLHOST style variables
    db_url = os.environ.get("DATABASE_URL") or os.environ.get("MYSQL_URL")
    if db_url:
        # Format: mysql://user:password@host:port/database
        m = re.match(r"mysql://([^:]+):([^@]+)@([^:]+):(\d+)/(.+)", db_url)
        if m:
            user, password, host, port, database = m.groups()
            return mysql.connector.connect(
                host=host, user=user, password=password,
                database=database, port=int(port)
            )

    return mysql.connector.connect(
        host=os.environ.get("MYSQLHOST", "localhost"),
        user=os.environ.get("MYSQLUSER", "root"),
        password=os.environ.get("MYSQLPASSWORD", ""),
        database=os.environ.get("MYSQLDATABASE", "capstone_db"),
        port=int(os.environ.get("MYSQLPORT", 3306))
    )

def init_db():
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(255),
                email VARCHAR(255) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title VARCHAR(255) NOT NULL,
                description TEXT,
                status VARCHAR(50) DEFAULT 'pending',
                user_id INT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INT AUTO_INCREMENT PRIMARY KEY,
                project_id INT,
                title VARCHAR(255) NOT NULL,
                status VARCHAR(50) DEFAULT 'todo',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.commit()
        cursor.close()
        db.close()
        print("Database initialized")
    except Error as e:
        print(f"DB init error: {e}")

# ---------- HOME / HEALTH ----------
@app.route("/")
def home():
    return jsonify({"message": "Capstone Project Management System", "status": "Running"})

@app.route("/api/health")
def health():
    try:
        db = get_db()
        db.close()
        return jsonify({"status": "ok", "db": "connected"})
    except Error as e:
        return jsonify({"status": "error", "db": str(e)}), 500

# ---------- AUTH ----------
@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(force=True, silent=True) or {}
    full_name = data.get("full_name") or data.get("name") or ""
    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400
    try:
        db = get_db()
        cursor = db.cursor()
        hashed = generate_password_hash(password)
        cursor.execute(
            "INSERT INTO users (full_name, email, password) VALUES (%s, %s, %s)",
            (full_name, email, hashed)
        )
        db.commit()
        cursor.close()
        db.close()
        return jsonify({"message": "Account created successfully"}), 201
    except Error as e:
        if "Duplicate entry" in str(e):
            return jsonify({"error": "Email already exists"}), 400
        return jsonify({"error": str(e)}), 500

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(force=True, silent=True) or {}
    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()
        db.close()
        if user and check_password_hash(user["password"], password):
            return jsonify({
                "message": "Login successful",
                "user": {"id": user["id"], "full_name": user["full_name"], "email": user["email"]}
            }), 200
        return jsonify({"error": "Invalid email or password"}), 401
    except Error as e:
        return jsonify({"error": str(e)}), 500

# ---------- USERS ----------
@app.route("/api/users", methods=["GET"])
def get_users():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT id, full_name, email, created_at FROM users")
        users = cursor.fetchall()
        cursor.close()
        db.close()
        return jsonify(users), 200
    except Error as e:
        return jsonify({"error": str(e)}), 500

# ---------- PROJECTS ----------
@app.route("/api/projects", methods=["GET"])
def get_projects():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM projects ORDER BY created_at DESC")
        rows = cursor.fetchall()
        cursor.close()
        db.close()
        return jsonify(rows), 200
    except Error as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/projects", methods=["POST"])
def create_project():
    data = request.get_json(force=True, silent=True) or {}
    title = data.get("title")
    description = data.get("description", "")
    status = data.get("status", "pending")
    user_id = data.get("user_id")
    if not title:
        return jsonify({"error": "Title is required"}), 400
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO projects (title, description, status, user_id) VALUES (%s, %s, %s, %s)",
            (title, description, status, user_id)
        )
        db.commit()
        cursor.close()
        db.close()
        return jsonify({"message": "Project created"}), 201
    except Error as e:
        return jsonify({"error": str(e)}), 500

# ---------- SERVE FRONTEND IF EXISTS ----------
@app.route("/<path:path>")
def serve_frontend(path):
    # If your frontend build is in ../frontend or frontend folder, serve it
    for folder in ["../frontend", "frontend", "../frontend/dist", "static"]:
        full = os.path.join(os.path.dirname(__file__), folder, path)
        if os.path.exists(full):
            return send_from_directory(os.path.join(os.path.dirname(__file__), folder), path)
    return jsonify({"error": "Not found"}), 404

if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
