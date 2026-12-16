
from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
CORS(app)

# DATABASE CONNECTION
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="capstone_db"
    )

# HOME ROUTE
@app.route("/")
def home():
    return jsonify({
        "message": "Capstone Project Management System API",
        "status": "Running"
    })

# DATABASE INITIALIZATION
@app.route("/api/health")
def health():
    try:
        db = get_db()
        db.close()
        return jsonify({"status": "Database connected"})
    except Error as e:
        return jsonify({"error": str(e)}), 500

# REGISTER USER
@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json() or {}

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not name or not email or not password:
        return jsonify({"error": "All fields are required"}), 400

    hashed_password = generate_password_hash(password)

    try:
        db = get_db()
        cursor = db.cursor()

        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (name, email, hashed_password)
        )

        db.commit()
        cursor.close()
        db.close()

        return jsonify({"message": "Registration successful"}), 201

    except Error:
        return jsonify({"error": "Registration failed. Email may already exist."}), 400

# LOGIN USER
@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json() or {}

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()
        cursor.close()
        db.close()

        if user and check_password_hash(user["password"], password):
            return jsonify({
                "message": "Login successful",
                "user": {
                    "id": user["id"],
                    "name": user["name"],
                    "email": user["email"]
                }
            })

        return jsonify({"error": "Invalid email or password"}), 401

    except Error as e:
        return jsonify({"error": str(e)}), 500

# GET PROJECTS
@app.route("/api/projects", methods=["GET"])
def get_projects():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("SELECT * FROM projects ORDER BY id DESC")
        projects = cursor.fetchall()

        cursor.close()
        db.close()

        return jsonify(projects)

    except Error as e:
        return jsonify({"error": str(e)}), 500

# ADD PROJECT
@app.route("/api/projects", methods=["POST"])
def add_project():
    data = request.get_json() or {}

    name = data.get("name")
    description = data.get("description", "")

    if not name:
        return jsonify({"error": "Project name is required"}), 400

    try:
        db = get_db()
        cursor = db.cursor()

        cursor.execute(
            "INSERT INTO projects (name, description) VALUES (%s, %s)",
            (name, description)
        )

        db.commit()
        project_id = cursor.lastrowid

        cursor.close()
        db.close()

        return jsonify({
            "message": "Project added successfully",
            "id": project_id
        }), 201

    except Error as e:
        return jsonify({"error": str(e)}), 500

# GET TASKS
@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("SELECT * FROM tasks ORDER BY id DESC")
        tasks = cursor.fetchall()

        cursor.close()
        db.close()

        return jsonify(tasks)

    except Error as e:
        return jsonify({"error": str(e)}), 500

# ADD TASK
@app.route("/api/tasks", methods=["POST"])
def add_task():
    data = request.get_json() or {}

    title = data.get("title")

    if not title:
        return jsonify({"error": "Task title is required"}), 400

    try:
        db = get_db()
        cursor = db.cursor()

        cursor.execute(
            "INSERT INTO tasks (title, status) VALUES (%s, %s)",
            (title, "Pending")
        )

        db.commit()
        task_id = cursor.lastrowid

        cursor.close()
        db.close()

        return jsonify({
            "message": "Task added successfully",
            "id": task_id
        }), 201

    except Error as e:
        return jsonify({"error": str(e)}), 500

# GET TEAM MEMBERS
@app.route("/api/members", methods=["GET"])
def get_members():
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("SELECT * FROM members ORDER BY id DESC")
        members = cursor.fetchall()

        cursor.close()
        db.close()

        return jsonify(members)

    except Error as e:
        return jsonify({"error": str(e)}), 500

# ADD TEAM MEMBER
@app.route("/api/members", methods=["POST"])
def add_member():
    data = request.get_json() or {}

    name = data.get("name")
    email = data.get("email")

    if not name or not email:
        return jsonify({"error": "Name and email are required"}), 400

    try:
        db = get_db()
        cursor = db.cursor()

        cursor.execute(
            "INSERT INTO members (name, email) VALUES (%s, %s)",
            (name, email)
        )

        db.commit()
        member_id = cursor.lastrowid

        cursor.close()
        db.close()

        return jsonify({
            "message": "Team member added successfully",
            "id": member_id
        }), 201

    except Error as e:
        return jsonify({"error": str(e)}), 500

# DASHBOARD SUMMARY
@app.route("/api/dashboard", methods=["GET"])
def dashboard():
    try:
        db = get_db()
        cursor = db.cursor()

        cursor.execute("SELECT COUNT(*) FROM projects")
        projects = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM tasks")
        tasks = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM members")
        members = cursor.fetchone()[0]

        cursor.close()
        db.close()

        return jsonify({
            "totalProjects": projects,
            "totalTasks": tasks,
            "totalMembers": members
        })

    except Error as e:
        return jsonify({"error": str(e)}), 500

# RUN SERVER
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
