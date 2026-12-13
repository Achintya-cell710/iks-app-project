# IKS App Backend

FastAPI backend for the Indian Knowledge System application.

## Requirements

- Python 3.11 or newer
- pip

## Local setup

From the repository root:

```bash
cd backend
python -m venv .venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies and configure the environment:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and adjust values only when needed. Never commit `.env`.

Run the development server:

```bash
uvicorn app.main:app --reload
```

The API is available at:

- Root: http://127.0.0.1:8000/
- Health check: http://127.0.0.1:8000/api/v1/health
- Interactive API docs: http://127.0.0.1:8000/docs

## Run tests

From the `backend/` directory:

```bash
pytest
```

## Current scope

This first backend milestone provides application configuration, versioned API routing, a health endpoint, and automated tests. Panchang calculations and database integration will be added in separate modules after their calculation conventions and data model are agreed upon.
