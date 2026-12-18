
import os
import sqlite3
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY", "local-development-key")

DB_NAME = os.environ.get("DATABASE_PATH", "feedback.db")


def get_db():
    folder = os.path.dirname(DB_NAME)
    if folder:
        os.makedirs(folder, exist_ok=True)

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('student','admin')),
                full_name TEXT NOT NULL
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                teacher TEXT NOT NULL,
                subject TEXT NOT NULL,
                rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
                comments TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(student_id) REFERENCES users(id),
                UNIQUE(student_id, teacher, subject)
            )
        """)

        count = db.execute(
            "SELECT COUNT(*) AS n FROM users"
        ).fetchone()["n"]

        # Create demo accounts only when credentials are configured.
        if count == 0:
            student_user = os.environ.get("STUDENT_USERNAME")
            student_pass = os.environ.get("STUDENT_PASSWORD")
            admin_user = os.environ.get("ADMIN_USERNAME")
            admin_pass = os.environ.get("ADMIN_PASSWORD")

            if all([student_user, student_pass, admin_user, admin_pass]):
                db.execute(
                    "INSERT INTO users(username,password,role,full_name) VALUES(?,?,?,?)",
                    (student_user, generate_password_hash(student_pass),
                     "student", "Demo Student")
                )
                db.execute(
                    "INSERT INTO users(username,password,role,full_name) VALUES(?,?,?,?)",
                    (admin_user, generate_password_hash(admin_pass),
                     "admin", "Administrator")
                )

        db.commit()


def login_required(role=None):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("login"))

            if role and session.get("role") != role:
                flash("You do not have permission to open that page.", "error")
                return redirect(url_for("home"))

            return fn(*args, **kwargs)
        return wrapper
    return decorator


@app.route("/")
def home():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))

    return redirect(url_for("student_dashboard"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        with get_db() as db:
            user = db.execute(
                "SELECT * FROM users WHERE username=?",
                (username,)
            ).fetchone()

        if user and check_password_hash(user["password"], password):
            session.update(
                user_id=user["id"],
                username=user["username"],
                full_name=user["full_name"],
                role=user["role"]
            )
            return redirect(url_for("home"))

        flash("Incorrect username or password.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/student")
@login_required("student")
def student_dashboard():
    with get_db() as db:
        records = db.execute(
            "SELECT * FROM feedback WHERE student_id=? ORDER BY created_at DESC",
            (session["user_id"],)
        ).fetchall()

    return render_template("student.html", records=records)


@app.route("/feedback", methods=["GET", "POST"])
@login_required("student")
def feedback():
    if request.method == "POST":
        teacher = request.form.get("teacher", "").strip()
        subject = request.form.get("subject", "").strip()
        comments = request.form.get("comments", "").strip()

        try:
            rating = int(request.form.get("rating", "0"))
        except ValueError:
            rating = 0

        if not teacher or not subject or not 1 <= rating <= 5:
            flash("Please fill all required fields and select a rating from 1 to 5.", "error")
        else:
            try:
                with get_db() as db:
                    db.execute(
                        """INSERT INTO feedback(student_id,teacher,subject,rating,comments)
                           VALUES(?,?,?,?,?)""",
                        (session["user_id"], teacher, subject, rating, comments)
                    )
                    db.commit()

                flash("Thank you! Your feedback has been submitted.", "success")
                return redirect(url_for("student_dashboard"))

            except sqlite3.IntegrityError:
                flash("You have already submitted feedback for this teacher and subject.", "error")

    return render_template("feedback.html")


@app.route("/admin")
@login_required("admin")
def admin_dashboard():
    with get_db() as db:
        summary = db.execute(
            """SELECT COUNT(*) AS total, ROUND(AVG(rating),2) AS average
               FROM feedback"""
        ).fetchone()

        rows = db.execute(
            """SELECT feedback.*, users.full_name
               FROM feedback JOIN users ON users.id=feedback.student_id
               ORDER BY feedback.created_at DESC"""
        ).fetchall()

        teacher_stats = db.execute(
            """SELECT teacher, COUNT(*) AS responses,
               ROUND(AVG(rating),2) AS average
               FROM feedback GROUP BY teacher ORDER BY average DESC"""
        ).fetchall()

    return render_template(
        "admin.html",
        summary=summary,
        rows=rows,
        teacher_stats=teacher_stats
    )


# Initialize database for both local Python and Gunicorn deployment.
init_db()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
