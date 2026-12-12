# React + Vite

This template provides a minimal setup to get React working in Vite with HMR and some Oxlint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Oxc](https://oxc.rs)
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/)

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Expanding the Oxlint configuration

If you are developing a production application, we recommend using TypeScript with type-aware lint rules enabled. Check out the [TS template](https://github.com/vitejs/vite/tree/main/packages/create-vite/template-react-ts) for information on how to integrate TypeScript and Oxlint's TypeScript related rules in your project.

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