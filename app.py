import os
from flask import Flask, render_template
import mysql.connector

app = Flask(__name__)

@app.route("/")
def home():
    return "Welcome to TrackNet!"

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

@app.route("/login")
def login():
    return render_template("login.html")

if __name__ == "__main__":
    app.run(debug=True)