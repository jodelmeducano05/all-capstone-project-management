import os
import re
from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
CORS(app)

def get_db():
    db_url = os.environ.get("DATABASE_URL") or os.environ.get("MYSQL_URL")
    if db_url:
        m = re.match(r"mysql://([^:]+):([^@]+)@([^:]+):(\d+)/(.+)", db_url)
        if m:
            user, password, host, port, database = m.groups()
            return mysql.connector.connect(host=host, user=user, password=password, database=database, port=int(port))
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
                name VARCHAR(255),
                email VARCHAR(255) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                description TEXT,
                status VARCHAR(50) DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title VARCHAR(255) NOT NULL,
                status VARCHAR(50) DEFAULT 'todo',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS members (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.commit()
        cursor.close()
        db.close()
        print("Database initialized")
    except Error as e:
        print(f"DB init error: {e}")

# IMPORTANT: Run init on import too, so it works with gunicorn
try:
    init_db()
except Exception as e:
    print(f"init_db on startup failed: {e}")

@app.route("/")
def home():
    return jsonify({"message": "Capstone API Running", "status": "ok"})

@app.route("/api/health")
def health():
    try:
        db = get_db()
        db.close()
        return jsonify({"status": "ok", "db": "connected"})
    except Error as e:
        return jsonify({"status": "error", "db": str(e)}), 500

# REGISTER - matches frontend: {name, email, password}
@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(force=True, silent=True) or {}
    name = data.get("name") or data.get("full_name") or ""
    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400
    try:
        db = get_db()
        cursor = db.cursor()
        hashed = generate_password_hash(password)
        cursor.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)", (name, email, hashed))
        db.commit()
        cursor.close()
        db.close()
        return jsonify({"message": "Account created successfully"}), 201
    except Error as e:
        if "Duplicate entry" in str(e):
            return jsonify({"error": "Email already exists"}), 400
        return jsonify({"error": str(e)}), 500

# LOGIN - returns user.name as frontend expects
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
            return jsonify({"message": "Login successful", "user": {"id": user["id"], "name": user["name"], "email": user["email"]}}), 200
        return jsonify({"error": "Invalid email or password"}), 401
    except Error as e:
        return jsonify({"error": str(e)}), 500

# PROJECTS - matches frontend: {name, description} / returns name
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
    name = data.get("name") or data.get("title") or ""
    description = data.get("description", "")
    if not name:
        return jsonify({"error": "Name is required"}), 400
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute("INSERT INTO projects (name, description) VALUES (%s, %s)", (name, description))
        db.commit()
        cursor.close()
        db.close()
        return jsonify({"message": "Project created"}), 201
    except Error as e:
        return jsonify({"error": str(e)}), 500

# TASKS
@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM tasks ORDER BY created_at DESC")
        rows = cursor.fetchall()
        cursor.close()
        db.close()
        return jsonify(rows), 200
    except Error as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/tasks", methods=["POST"])
def create_task():
    data = request.get_json(force=True, silent=True) or {}
    title = data.get("title") or ""
    if not title:
        return jsonify({"error": "Title is required"}), 400
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute("INSERT INTO tasks (title) VALUES (%s)", (title,))
        db.commit()
        cursor.close()
        db.close()
        return jsonify({"message": "Task created"}), 201
    except Error as e:
        return jsonify({"error": str(e)}), 500

# MEMBERS
@app.route("/api/members", methods=["GET"])
def get_members():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM members ORDER BY created_at DESC")
        rows = cursor.fetchall()
        cursor.close()
        db.close()
        return jsonify(rows), 200
    except Error as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/members", methods=["POST"])
def create_member():
    data = request.get_json(force=True, silent=True) or {}
    name = data.get("name") or ""
    email = data.get("email") or ""
    if not name:
        return jsonify({"error": "Name is required"}), 400
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute("INSERT INTO members (name, email) VALUES (%s, %s)", (name, email))
        db.commit()
        cursor.close()
        db.close()
        return jsonify({"message": "Member added"}), 201
    except Error as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
