# TrackNet
A web application for organizing network devices.

## How To Run Locally

1. Install Python and MySQL.
2. Clone the TrackNet repository and open it in VS Code.
3. Run these commands in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

4. Create a MySQL database named "tracknet", select it, and type in the code in "database.sql".

5. Set your database password and secret key:

```powershell
$env:TRACKNET_DB_PASSWORD = Read-Host "Enter your MySQL password"
$env:TRACKNET_SECRET_KEY = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
```

6. Start the app.

```powershell
.\.venv\Scripts\python.exe -m flask --app app run --port 5001
```

7. Open http://127.0.0.1:5001 in a browser.

Create an account and manage devices.
