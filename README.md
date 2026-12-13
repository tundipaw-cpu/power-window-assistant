
# Power Window Assistant

**A household energy readiness planner for planned and unexpected power outages.**

Power Window Assistant is a hackathon MVP designed to help households and small businesses in Ghana prepare for limited electricity availability, prioritize essential devices, and recover after power restoration.

## Live Demo

**Try the application:**

https://power-window-assistant.pages.dev

**Backend API documentation:**

https://power-window-assistant-api.onrender.com/docs

## The Problem

Power outages can interrupt communication, refrigeration, lighting, work, and other essential activities.

When electricity is available for a limited time, people need to decide which devices should be charged or checked first.

During an unexpected outage, those decisions become more urgent.

## Our Solution

Power Window Assistant helps users:

- Register household devices and their current condition.
- Assign priorities: Critical, Important, or Optional.
- Track battery charge levels where applicable.
- Prepare for planned power outages.
- Identify important actions during unexpected outages.
- Review recovery actions after electricity returns.

The application uses a rule-based decision engine to generate prioritized recommendations.

## Four Operating Modes

### 1. Power Available

Evaluates device readiness while electricity is available.

The system identifies devices requiring attention and helps users prepare before an outage.

### 2. Planned Outage

Helps users prepare when an upcoming power interruption is expected.

Recommendations consider the remaining preparation time and device priorities.

### 3. Unexpected Outage

Provides emergency readiness recommendations when electricity becomes unavailable without warning.

The interface displays an emergency action list and general safety guidance.

### 4. Power Restored

Provides a recovery checklist after the user confirms that electricity has returned.

Recovery recommendations are not instructions to switch electrical equipment on in a particular order.

## Main Features

- Device registration and management
- Fifteen supported device types
- Editable device states, priorities, and charge levels
- Rule-based readiness evaluation
- Prioritized action lists
- Planned and unexpected outage workflows
- Power restoration checklist
- Manual recalculation and refresh
- Responsive web interface

## Technology Stack

**Frontend**
- React
- Vite
- JavaScript
- CSS
- Cloudflare Pages

**Backend**
- Python
- FastAPI
- SQLite
- Rule-based evaluation engine
- Render

**Version Control**
- Git
- GitHub

## Run Locally

### Requirements

- Python
- Node.js and npm
- Git (optional)

### 1. Clone the repository

```bash
git clone https://github.com/tundipaw-cpu/power-window-assistant.git
cd power-window-assistant
```

### 2. Start the backend

In a terminal:

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment.

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies and run FastAPI:

```bash
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Backend API documentation:

http://127.0.0.1:8000/docs

The SQLite database and its tables are created automatically when the backend starts.

### 3. Start the frontend

Open another terminal in the project root:

```bash
cd frontend
npm ci
npm run dev
```

Open the local address displayed by Vite, normally:

http://localhost:5173

The frontend uses `http://127.0.0.1:8000` as its default API address.

For a different backend, configure the Vite environment variable `VITE_API_URL`.

## Deployment

- Frontend: Cloudflare Pages
- Backend: Render
- API configuration: `VITE_API_URL`
- Allowed frontend origins: `CORS_ORIGINS`

Production settings must include the correct frontend origin in the backend CORS configuration.

## Current MVP Limitations

This is a hackathon prototype, not a production energy management system.

- The public demonstration uses a shared SQLite database without user accounts or authentication.
- Data stored on the current free hosting configuration is not guaranteed to persist after service restarts or redeployment.
- The application does not automatically detect electricity outages or control physical devices.
- Device status and battery levels are entered manually.
- Recovery recommendations are informational and do not replace electrical safety procedures.
- The current interface is in English; additional language support is planned.

**Use fictional test devices only. Do not enter personal or sensitive information into the public demonstration.**

## Future Improvements

- Persistent storage and separate user accounts
- Additional language support, including Twi
- Improved energy consumption estimates
- More detailed device scheduling
- Further usability and accessibility testing

## Project Status

Functional hackathon MVP with publicly deployed frontend and backend.

Developed for the Hackathon 2026 Challenge.
