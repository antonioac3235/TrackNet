# TrackNet – IT Asset Management System

TrackNet is a web-based IT asset management application designed to organize, track, and manage network devices and IT equipment.

This application was independently developed as my senior capstone project at Lewis University in Fall 2026.

## Features

- User registration and authentication
- Dashboard with inventory statistics
- Device registration and management
- Inventory search and filtering
- Device status updates
- IP and MAC address tracking
- Serial number and operating system tracking
- Equipment assignment tracking
- Account-based access controls

## Technologies Used

- Python
- Flask
- MySQL
- HTML
- CSS
- JavaScript
- Git and GitHub
- Railway
- Gunicorn

## Screenshots

### Login
![Login](screenshots/login.png)

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Device Inventory
![Device Inventory](screenshots/inventory.png)

### Add Device
![Add Device](screenshots/add-device.png)

## How to Run Locally

### 1. Install Requirements

Install Python and MySQL on your computer.

### 2. Clone the Repository

Clone the TrackNet repository and open it in Visual Studio Code.

```powershell
git clone https://github.com/antonioac3235/TrackNet.git
cd TrackNet
```

### 3. Set Up the Virtual Environment

Run the following commands in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 4. Set Up the Database

Create a MySQL database named `tracknet`, select it, and execute the SQL commands provided in `database.sql`.

### 5. Configure Environment Variables

```powershell
$env:TRACKNET_DB_PASSWORD = Read-Host "Enter your MySQL password"
$env:TRACKNET_SECRET_KEY = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
```

### 6. Start the Application

```powershell
.\.venv\Scripts\python.exe -m flask --app app run --port 5001
```

### 7. Open the Application

Open the following address in your browser:

http://127.0.0.1:5001

Create an account and begin managing devices.

## Author

Antonio Ceballos

- Bachelor of Science in Computer Science
- Lewis University
- Senior Capstone Project – Fall 2026
