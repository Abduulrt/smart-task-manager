from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)

# Database configuration
DATABASE = os.path.join(app.root_path, "tasks.db")


# Connect to database
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database and table
def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            priority TEXT DEFAULT 'Medium',
            due_date TEXT,
            completed INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


# Convert database rows into dictionaries
def get_tasks():
    conn = get_db_connection()

    tasks = conn.execute(
        "SELECT * FROM tasks ORDER BY id DESC"
    ).fetchall()

    conn.close()

    result = []

    for task in tasks:
        task = dict(task)
        task["completed"] = bool(task["completed"])
        result.append(task)

    return result


# HOME / DASHBOARD
@app.route("/")
def index():
    tasks = get_tasks()
    return render_template("index.html", tasks=tasks)


# ADD NEW TASK
@app.route("/add", methods=["POST"])
def add_task():

    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    priority = request.form.get("priority", "Medium")
    due_date = request.form.get("due_date", "").strip()

    if not title:
        return redirect(url_for("index"))

    if priority not in ["Low", "Medium", "High"]:
        priority = "Medium"

    conn = get_db_connection()

    conn.execute("""
        INSERT INTO tasks (title, description, priority, due_date)
        VALUES (?, ?, ?, ?)
    """, (title, description, priority, due_date))

    conn.commit()
    conn.close()

    return redirect(url_for("index"))


# EDIT TASK
@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):

    conn = get_db_connection()

    task = conn.execute(
        "SELECT * FROM tasks WHERE id = ?",
        (task_id,)
    ).fetchone()

    if task is None:
        conn.close()
        return "Task not found", 404

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        priority = request.form.get("priority", "Medium")
        due_date = request.form.get("due_date", "").strip()

        if not title:
            conn.close()
            return "Task title is required", 400

        if priority not in ["Low", "Medium", "High"]:
            priority = "Medium"

        conn.execute("""
            UPDATE tasks
            SET title = ?,
                description = ?,
                priority = ?,
                due_date = ?
            WHERE id = ?
        """, (title, description, priority, due_date, task_id))

        conn.commit()
        conn.close()

        return redirect(url_for("index"))

    task = dict(task)
    conn.close()

    return render_template("edit.html", task=task)


# DELETE TASK
@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("index"))


# MARK TASK AS COMPLETED / NOT COMPLETED
@app.route("/toggle/<int:task_id>", methods=["POST"])
def toggle_task(task_id):

    conn = get_db_connection()

    conn.execute("""
        UPDATE tasks
        SET completed = CASE
            WHEN completed = 0 THEN 1
            ELSE 0
        END
        WHERE id = ?
    """, (task_id,))

    conn.commit()
    conn.close()

    return redirect(url_for("index"))


# START APPLICATION
if __name__ == "__main__":

    init_db()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
