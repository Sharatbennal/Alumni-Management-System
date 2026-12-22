import os
import sqlite3
from flask import Flask, g, render_template, request, redirect, url_for, flash

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("ALUMNI_DB", os.path.join(BASE, "alumni.db"))
SQL_DIR = os.path.join(BASE, "database")

app = Flask(__name__)
app.secret_key = "change-this-secret-key"


# ---------- database helpers ----------
def init_db():
    if os.path.exists(DB_PATH):
        return
    conn = sqlite3.connect(DB_PATH)
    for f in ("schema.sql", "views_triggers.sql", "seed.sql"):
        with open(os.path.join(SQL_DIR, f), encoding="utf-8") as fh:
            conn.executescript(fh.read())
    conn.commit()
    conn.close()


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def q(sql, args=()):
    return get_db().execute(sql, args).fetchall()


def one(sql, args=()):
    return get_db().execute(sql, args).fetchone()


def run(sql, args=()):
    db = get_db()
    cur = db.execute(sql, args)
    db.commit()
    return cur


# ---------- dashboard ----------
@app.route("/")
def dashboard():
    stats = {
        "alumni": one("SELECT COUNT(*) c FROM Alumni")["c"],
        "events": one("SELECT COUNT(*) c FROM Event")["c"],
        "donations": one("SELECT COALESCE(SUM(amount),0) c FROM Donation")["c"],
        "employed": one("SELECT COUNT(DISTINCT alumni_id) c FROM Employment")["c"],
    }
    recent = q("SELECT * FROM v_alumni_details ORDER BY alumni_id DESC LIMIT 5")
    events = q("SELECT * FROM Event ORDER BY date DESC LIMIT 5")
    return render_template("dashboard.html", stats=stats, recent=recent, events=events)


# ---------- alumni ----------
@app.route("/alumni")
def alumni_list():
    term = request.args.get("q", "").strip()
    like = f"%{term}%"
    rows = q("""SELECT a.alumni_id, a.name, a.email, a.graduation_year, d.name AS department,
                       (SELECT company FROM Employment e WHERE e.alumni_id=a.alumni_id
                        ORDER BY start_date DESC LIMIT 1) AS company
                FROM Alumni a JOIN Department d ON d.department_id=a.department_id
                WHERE a.name LIKE ? OR a.email LIKE ? OR d.name LIKE ?
                   OR CAST(a.graduation_year AS TEXT) LIKE ?
                   OR EXISTS (SELECT 1 FROM Employment e WHERE e.alumni_id=a.alumni_id AND e.company LIKE ?)
                ORDER BY a.name""", (like, like, like, like, like))
    return render_template("alumni_list.html", rows=rows, term=term)


@app.route("/alumni/add", methods=["GET", "POST"])
def alumni_add():
    if request.method == "POST":
        f = request.form
        try:
            cur = run("INSERT INTO Alumni (name,email,phone,graduation_year,department_id) VALUES (?,?,?,?,?)",
                      (f["name"].strip(), f["email"].strip(), f["phone"].strip(),
                       int(f["graduation_year"]), int(f["department_id"])))
            flash("Alumni added successfully.", "ok")
            return redirect(url_for("alumni_detail", alumni_id=cur.lastrowid))
        except (sqlite3.IntegrityError, ValueError) as e:
            flash(f"Could not add alumni: {e}", "err")
    return render_template("alumni_form.html", a=None, depts=q("SELECT * FROM Department ORDER BY name"))


@app.route("/alumni/<int:alumni_id>")
def alumni_detail(alumni_id):
    a = one("""SELECT a.*, d.name AS department FROM Alumni a
               JOIN Department d ON d.department_id=a.department_id WHERE alumni_id=?""", (alumni_id,))
    if not a:
        flash("Alumni not found.", "err")
        return redirect(url_for("alumni_list"))
    return render_template(
        "alumni_detail.html", a=a,
        jobs=q("SELECT * FROM Employment WHERE alumni_id=? ORDER BY start_date DESC", (alumni_id,)),
        gifts=q("SELECT * FROM Donation WHERE alumni_id=? ORDER BY date DESC", (alumni_id,)),
        evs=q("""SELECT e.* FROM Event e JOIN Event_Attendance ea ON ea.event_id=e.event_id
                 WHERE ea.alumni_id=? ORDER BY e.date DESC""", (alumni_id,)))


@app.route("/alumni/<int:alumni_id>/edit", methods=["GET", "POST"])
def alumni_edit(alumni_id):
    a = one("SELECT * FROM Alumni WHERE alumni_id=?", (alumni_id,))
    if not a:
        return redirect(url_for("alumni_list"))
    if request.method == "POST":
        f = request.form
        try:
            run("""UPDATE Alumni SET name=?, email=?, phone=?, graduation_year=?, department_id=?
                   WHERE alumni_id=?""",
                (f["name"].strip(), f["email"].strip(), f["phone"].strip(),
                 int(f["graduation_year"]), int(f["department_id"]), alumni_id))
            flash("Alumni updated.", "ok")
            return redirect(url_for("alumni_detail", alumni_id=alumni_id))
        except (sqlite3.IntegrityError, ValueError) as e:
            flash(f"Could not update: {e}", "err")
    return render_template("alumni_form.html", a=a, depts=q("SELECT * FROM Department ORDER BY name"))


@app.route("/alumni/<int:alumni_id>/delete", methods=["POST"])
def alumni_delete(alumni_id):
    run("DELETE FROM Alumni WHERE alumni_id=?", (alumni_id,))
    flash("Alumni deleted.", "ok")
    return redirect(url_for("alumni_list"))


@app.route("/alumni/<int:alumni_id>/employment", methods=["POST"])
def employment_add(alumni_id):
    f = request.form
    try:
        run("INSERT INTO Employment (alumni_id,company,designation,start_date) VALUES (?,?,?,?)",
            (alumni_id, f["company"].strip(), f["designation"].strip(), f["start_date"]))
        flash("Employment added.", "ok")
    except sqlite3.IntegrityError as e:
        flash(f"Could not add: {e}", "err")
    return redirect(url_for("alumni_detail", alumni_id=alumni_id))


@app.route("/employment/<int:emp_id>/delete", methods=["POST"])
def employment_delete(emp_id):
    row = one("SELECT alumni_id FROM Employment WHERE emp_id=?", (emp_id,))
    run("DELETE FROM Employment WHERE emp_id=?", (emp_id,))
    flash("Employment removed.", "ok")
    return redirect(url_for("alumni_detail", alumni_id=row["alumni_id"]) if row else url_for("alumni_list"))


# ---------- events ----------
@app.route("/events", methods=["GET", "POST"])
def events():
    if request.method == "POST":
        f = request.form
        run("INSERT INTO Event (title,date,venue) VALUES (?,?,?)",
            (f["title"].strip(), f["date"], f["venue"].strip()))
        flash("Event created.", "ok")
        return redirect(url_for("events"))
    rows = q("""SELECT e.*, COUNT(ea.alumni_id) AS attendees FROM Event e
                LEFT JOIN Event_Attendance ea ON ea.event_id=e.event_id
                GROUP BY e.event_id ORDER BY e.date DESC""")
    return render_template("events.html", rows=rows)


@app.route("/events/<int:event_id>", methods=["GET", "POST"])
def event_detail(event_id):
    ev = one("SELECT * FROM Event WHERE event_id=?", (event_id,))
    if not ev:
        return redirect(url_for("events"))
    if request.method == "POST":
        try:
            run("INSERT INTO Event_Attendance VALUES (?,?)", (event_id, int(request.form["alumni_id"])))
            flash("Attendance recorded.", "ok")
        except (sqlite3.IntegrityError, ValueError) as e:
            flash(f"Could not record: {e}", "err")
        return redirect(url_for("event_detail", event_id=event_id))
    people = q("""SELECT a.alumni_id, a.name, a.email, a.graduation_year FROM Event_Attendance ea
                  JOIN Alumni a ON a.alumni_id=ea.alumni_id WHERE ea.event_id=? ORDER BY a.name""", (event_id,))
    others = q("""SELECT alumni_id, name FROM Alumni WHERE alumni_id NOT IN
                  (SELECT alumni_id FROM Event_Attendance WHERE event_id=?) ORDER BY name""", (event_id,))
    return render_template("event_detail.html", ev=ev, people=people, others=others)


@app.route("/events/<int:event_id>/delete", methods=["POST"])
def event_delete(event_id):
    run("DELETE FROM Event WHERE event_id=?", (event_id,))
    flash("Event deleted.", "ok")
    return redirect(url_for("events"))


# ---------- donations ----------
@app.route("/donations", methods=["GET", "POST"])
def donations():
    if request.method == "POST":
        f = request.form
        try:
            run("INSERT INTO Donation (alumni_id,amount,date) VALUES (?,?,?)",
                (int(f["alumni_id"]), float(f["amount"]), f["date"]))
            flash("Donation recorded.", "ok")
        except (sqlite3.IntegrityError, ValueError) as e:
            flash(f"Could not record: {e}", "err")
        return redirect(url_for("donations"))
    rows = q("""SELECT dn.donation_id, a.alumni_id, a.name, dn.amount, dn.date FROM Donation dn
                JOIN Alumni a ON a.alumni_id=dn.alumni_id ORDER BY dn.date DESC""")
    total = one("SELECT COALESCE(SUM(amount),0) c FROM Donation")["c"]
    return render_template("donations.html", rows=rows, total=total,
                           people=q("SELECT alumni_id, name FROM Alumni ORDER BY name"))


# ---------- reports ----------
@app.route("/reports")
def reports():
    return render_template(
        "reports.html",
        batches=q("SELECT graduation_year AS label, COUNT(*) AS n FROM Alumni GROUP BY graduation_year ORDER BY 1"),
        depts=q("""SELECT d.name AS label, COUNT(a.alumni_id) AS n FROM Department d
                   LEFT JOIN Alumni a ON a.department_id=d.department_id GROUP BY d.name ORDER BY n DESC"""),
        donors=q("SELECT name, donations, total FROM v_donation_summary ORDER BY total DESC"),
        attendance=q("""SELECT e.title AS label, COUNT(ea.alumni_id) AS n FROM Event e
                        LEFT JOIN Event_Attendance ea ON ea.event_id=e.event_id GROUP BY e.event_id"""),
        unemployed=q("SELECT alumni_id, name, graduation_year FROM Alumni "
                     "WHERE alumni_id NOT IN (SELECT alumni_id FROM Employment)"),
        log=q("SELECT * FROM Donation_Log ORDER BY log_id DESC LIMIT 5"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
