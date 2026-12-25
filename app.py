from dotenv import load_dotenv
import os
load_dotenv()
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import (
    LoginManager, UserMixin, login_user,
    login_required, logout_user
)
import sqlite3

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

# Flask Login Configuration
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


# Database Connection
def get_db_connection():
    conn = sqlite3.connect("crm.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create Database Tables
def create_tables():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            source TEXT,
            status TEXT DEFAULT 'New',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id INTEGER NOT NULL,
            note TEXT NOT NULL,
            follow_up_date TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (lead_id) REFERENCES leads(id)
        )
    """)

    conn.commit()
    conn.close()


# Admin User
class Admin(UserMixin):
    id = "admin"


@login_manager.user_loader
def load_user(user_id):
    if user_id == "admin":
        return Admin()
    return None


# Admin Login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if (username == os.getenv("ADMIN_USERNAME") and
        password == os.getenv("ADMIN_PASSWORD")):
            login_user(Admin())
            return redirect(url_for("dashboard"))

        flash("Invalid username or password.")

    return render_template("login.html")


# Dashboard with Search
@app.route("/")
@login_required
def dashboard():

    search = request.args.get("search", "").strip()

    conn = get_db_connection()

    # Search leads by name or email
    leads = conn.execute("""
        SELECT * FROM leads
        WHERE name LIKE ? OR email LIKE ?
        ORDER BY id DESC
    """, (f"%{search}%", f"%{search}%")).fetchall()

    # Lead Summary
    total_leads = conn.execute(
        "SELECT COUNT(*) FROM leads"
    ).fetchone()[0]

    new_leads = conn.execute(
        "SELECT COUNT(*) FROM leads WHERE status='New'"
    ).fetchone()[0]

    contacted_leads = conn.execute(
        "SELECT COUNT(*) FROM leads WHERE status='Contacted'"
    ).fetchone()[0]

    converted_leads = conn.execute(
        "SELECT COUNT(*) FROM leads WHERE status='Converted'"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        leads=leads,
        total_leads=total_leads,
        new_leads=new_leads,
        contacted_leads=contacted_leads,
        converted_leads=converted_leads,
        search=search
    )


# Add New Lead
@app.route("/add-lead", methods=["GET", "POST"])
@login_required
def add_lead():

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip()
        source = request.form["source"]

        if not name or not email:
            flash("Name and email are required.")
            return redirect(url_for("add_lead"))

        conn = get_db_connection()

        conn.execute("""
            INSERT INTO leads (name, email, source, status)
            VALUES (?, ?, ?, ?)
        """, (name, email, source, "New"))

        conn.commit()
        conn.close()

        flash("New lead added successfully!")

        return redirect(url_for("dashboard"))

    return render_template("add_lead.html")


# Update Lead Status
@app.route("/update-status/<int:lead_id>", methods=["POST"])
@login_required
def update_status(lead_id):

    status = request.form.get("status")

    allowed_statuses = ["New", "Contacted", "Converted"]

    if status not in allowed_statuses:
        flash("Invalid lead status.")
        return redirect(url_for("dashboard"))

    conn = get_db_connection()

    result = conn.execute(
        "UPDATE leads SET status = ? WHERE id = ?",
        (status, lead_id)
    )

    conn.commit()
    updated = result.rowcount
    conn.close()

    if updated:
        flash("Lead status updated successfully!")
    else:
        flash("Lead not found.")

    return redirect(url_for("dashboard"))


# Lead Details and Notes
@app.route("/lead/<int:lead_id>", methods=["GET", "POST"])
@login_required
def lead_details(lead_id):

    conn = get_db_connection()

    lead = conn.execute(
        "SELECT * FROM leads WHERE id = ?",
        (lead_id,)
    ).fetchone()

    if lead is None:
        conn.close()
        return "Lead not found", 404

    if request.method == "POST":

        note = request.form.get("note", "").strip()
        follow_up_date = request.form.get("follow_up_date", "")

        if not note:
            conn.close()
            flash("Please enter a note.")
            return redirect(url_for("lead_details", lead_id=lead_id))

        conn.execute("""
            INSERT INTO notes (lead_id, note, follow_up_date)
            VALUES (?, ?, ?)
        """, (lead_id, note, follow_up_date))

        conn.commit()
        conn.close()

        flash("Note added successfully!")

        return redirect(url_for("lead_details", lead_id=lead_id))

    notes = conn.execute("""
        SELECT * FROM notes
        WHERE lead_id = ?
        ORDER BY id DESC
    """, (lead_id,)).fetchall()

    conn.close()

    return render_template(
        "lead_details.html",
        lead=lead,
        notes=notes
    )


# Edit Lead
@app.route("/edit-lead/<int:lead_id>", methods=["GET", "POST"])
@login_required
def edit_lead(lead_id):

    conn = get_db_connection()

    lead = conn.execute(
        "SELECT * FROM leads WHERE id = ?",
        (lead_id,)
    ).fetchone()

    if lead is None:
        conn.close()
        return "Lead not found", 404

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip()
        source = request.form["source"]

        if not name or not email:
            conn.close()
            flash("Name and email are required.")
            return redirect(url_for("edit_lead", lead_id=lead_id))

        conn.execute("""
            UPDATE leads
            SET name = ?, email = ?, source = ?
            WHERE id = ?
        """, (name, email, source, lead_id))

        conn.commit()
        conn.close()

        flash("Lead updated successfully!")

        return redirect(url_for("dashboard"))

    conn.close()

    return render_template("edit_lead.html", lead=lead)


# Delete Lead
@app.route("/delete-lead/<int:lead_id>", methods=["POST"])
@login_required
def delete_lead(lead_id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM notes WHERE lead_id = ?",
        (lead_id,)
    )

    result = conn.execute(
        "DELETE FROM leads WHERE id = ?",
        (lead_id,)
    )

    conn.commit()

    deleted = result.rowcount

    conn.close()

    if deleted:
        flash("Lead deleted successfully!")
    else:
        flash("Lead not found.")

    return redirect(url_for("dashboard"))


# Admin Logout
@app.route("/logout")
@login_required
def logout():

    logout_user()

    return redirect(url_for("login"))


# Run Application
if __name__ == "__main__":

    create_tables()

    app.run(debug=True)

