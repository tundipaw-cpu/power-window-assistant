# Power Window Assistant

Hackathon MVP for household and small-business energy readiness during planned and unexpected power outages in Ghana.
Current status: React frontend and FastAPI backend are connected and working.
## Run frontend

cd frontend
npm install
npm run dev

## Run backend

cd backend
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload

## Project structure

frontend/
- React + Vite user interface

backend/
- main.py — FastAPI app entry point
- database.py — SQLite connection and table creation
- devices.py — device-related API routes
- power_window.db — SQLite database
- requirements.txt — Python dependencies

docs/
- project notes and documentation

## Current backend status

- FastAPI is running
- React frontend connects to FastAPI
- SQLite is connected
- devices table exists
- GET /devices reads device data from SQLite

## Run frontend

cd frontend
npm install
npm run dev

## Run backend

cd backend
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload

## Next development step

My Devices:
- create a real POST /devices endpoint
- add devices from user input
- connect the frontend form to the backend