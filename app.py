import os
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import check_password_hash, generate_password_hash
import mysql.connector

app = Flask(__name__)
app.secret_key = os.environ["TRACKNET_SECRET_KEY"]


@app.route("/")
def home():
    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.environ["TRACKNET_DB_PASSWORD"],
        database="tracknet"
    )

    cursor = connection.cursor()

    cursor.execute(
        "SELECT status, COUNT(*) FROM devices WHERE user_id = %s GROUP BY status",
        (session["user_id"],)
    )

    results = cursor.fetchall()

    cursor.close()
    connection.close()

    counts = {
        "Active": 0,
        "In Storage": 0,
        "Lost": 0,
        "Retired": 0
    }

    for status, count in results:
        if status in counts:
            counts[status] = count

    total = sum(counts.values())

    return render_template("dashboard.html", counts=counts, total=total)


@app.route("/test-db")
def test_db():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password=os.environ["TRACKNET_DB_PASSWORD"],
            database="tracknet"
        )

        cursor = connection.cursor()
        cursor.execute("SHOW TABLES")
        tables = [row[0] for row in cursor.fetchall()]

        cursor.close()
        connection.close()

        return "Database connected! Tables: " + ", ".join(tables)

    except mysql.connector.Error:
        return "Could not connect to the database.", 500

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password=os.environ["TRACKNET_DB_PASSWORD"],
            database="tracknet"
        )

        cursor = connection.cursor()
        cursor.execute(
            "SELECT id, password_hash FROM users WHERE username = %s",
            (username,)
        )
        user = cursor.fetchone()

        cursor.close()
        connection.close()

        if user and check_password_hash(user[1], password):
            session["user_id"] = user[0]
            return redirect(url_for("home"))

        error = "Incorrect username or password."

    return render_template("login.html", error=error)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if not username or len(username) > 50:
            return render_template("register.html", error="Enter a valid username.")

        if len(password) < 8:
            return render_template("register.html", error="Password must be at least 8 characters.")

        if password != confirm_password:
            return render_template("register.html", error="Passwords do not match.")

        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password=os.environ["TRACKNET_DB_PASSWORD"],
            database="tracknet"
        )

        cursor = connection.cursor()

        password_hash = generate_password_hash(password)

        try:
            cursor.execute(
                "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                (username, password_hash)
            )
            connection.commit()

        except mysql.connector.IntegrityError as error:
            if error.errno == 1062:
                return render_template("register.html", error="Username already exists.")
            raise

        finally:
            cursor.close()
            connection.close()

        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/add-device", methods=["GET", "POST"])
def add_device():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password=os.environ["TRACKNET_DB_PASSWORD"],
            database="tracknet"
        )

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO devices (
                hostname, device_type, make_model, serial_number,
                ip_address, mac_address, operating_system,
                assigned_user, location, status, notes, user_id
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            request.form["hostname"],
            request.form["device_type"],
            request.form["make_model"],
            request.form["serial_number"],
            request.form["ip_address"],
            request.form["mac_address"],
            request.form.get("operating_system") or None,
            request.form["assigned_user"],
            request.form["location"],
            request.form["status"],
            request.form.get("notes") or None,
            session["user_id"]
        ))

        connection.commit()
        cursor.close()
        connection.close()

        return redirect(url_for("home"))

    return render_template("add_device.html")


@app.route("/inventory")
def inventory():
    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.environ["TRACKNET_DB_PASSWORD"],
        database="tracknet"
    )

    search = request.args.get("search", "").strip()
    device_types = request.args.getlist("device_type")
    statuses = request.args.getlist("status")

    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM devices WHERE user_id = %s"
    params = [session["user_id"]]

    if search:
        query += """
            AND (hostname LIKE %s
            OR device_type LIKE %s
            OR make_model LIKE %s
            OR ip_address LIKE %s)
        """
        params.extend([f"%{search}%"] * 4)

    if device_types:
        placeholders = ", ".join(["%s"] * len(device_types))
        query += f" AND device_type IN ({placeholders})"
        params.extend(device_types)

    if statuses:
        placeholders = ", ".join(["%s"] * len(statuses))
        query += f" AND status IN ({placeholders})"
        params.extend(statuses)

    query += " ORDER BY hostname"

    cursor.execute(query, params)
    devices = cursor.fetchall()


    cursor.close()
    connection.close()

    return render_template("inventory.html", devices=devices)


@app.route("/device/<int:device_id>")
def device_details(device_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.environ["TRACKNET_DB_PASSWORD"],
        database="tracknet"
    )

    cursor = connection.cursor(dictionary=True, buffered=True)

    cursor.execute(
        "SELECT * FROM devices WHERE id = %s AND user_id = %s",
        (device_id, session["user_id"])
    )

    device = cursor.fetchone()

    cursor.close()
    connection.close()

    if device is None:
        return "Device not found", 404

    return render_template("device_details.html", device=device)


@app.route("/edit-device/<int:device_id>", methods=["GET", "POST"])
def edit_device(device_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.environ["TRACKNET_DB_PASSWORD"],
        database="tracknet"
    )

    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":
        hostname = request.form["hostname"]
        device_type = request.form["device_type"]
        make_model = request.form["make_model"]
        serial_number = request.form["serial_number"]
        ip_address = request.form["ip_address"]
        mac_address = request.form["mac_address"]
        operating_system = request.form["operating_system"]
        assigned_user = request.form["assigned_user"]
        location = request.form["location"]
        status = request.form["status"]
        notes = request.form["notes"]

        cursor.execute("""
            UPDATE devices
            SET hostname = %s,
                device_type = %s,
                make_model = %s,
                serial_number = %s,
                ip_address = %s,
                mac_address = %s,
                operating_system = %s,
                assigned_user = %s,
                location = %s,
                status = %s,
                notes = %s
     
            WHERE id = %s AND user_id = %s
        """, (
            hostname, device_type, make_model, serial_number,
            ip_address, mac_address, operating_system,
            assigned_user, location, status, notes, device_id,
            session["user_id"]
        ))

        connection.commit()
        cursor.close()
        connection.close()

        return redirect(url_for("device_details", device_id=device_id))

    cursor.execute(
        "SELECT * FROM devices WHERE id = %s AND user_id = %s",
        (device_id, session["user_id"])
    )

    device = cursor.fetchone()

    cursor.close()
    connection.close()

    if device is None:
        return "Device not found", 404

    return render_template("edit_device.html", device=device)


@app.route("/change-status/<int:device_id>", methods=["POST"])
def change_status(device_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    status = request.form.get("status")

    allowed_statuses = ["Active", "In Storage", "Lost", "Retired"]

    if status not in allowed_statuses:
        return "Invalid status", 400

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.environ["TRACKNET_DB_PASSWORD"],
        database="tracknet"
    )

    cursor = connection.cursor()
    cursor.execute(
        "UPDATE devices SET status = %s WHERE id = %s AND user_id = %s",
        (status, device_id, session["user_id"])
    )

    connection.commit()

    cursor.close()
    connection.close()

    return_to = request.form.get("return_to", "")

    if return_to.startswith("/inventory?") or return_to == "/inventory":
        return redirect(return_to)

    return redirect(url_for("inventory"))



if __name__ == "__main__":
    app.run(debug=True)