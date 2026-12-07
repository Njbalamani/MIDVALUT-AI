# Installation Guide (Windows PowerShell) - MidValut-AI

## Prerequisites
- Python 3.12+
- Node.js 20+ and npm
- Git
- (Optional) PostgreSQL 15+ and Redis

## 1. Clone
```powershell
git clone https://github.com/Njbalamani/MIDVALUT-AI.git
cd MIDVALUT-AI
```

## 2. Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe .\seed.py
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

## 3. Frontend
```powershell
cd ..\frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open http://localhost:5173

## PostgreSQL (optional)
1. Create DB `medvault`.
2. Set in `backend/.env`:
   `DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/medvault`
3. Run seed/start.

## Notes
- Default dev DB is SQLite (`medvault.db`) for easy local runs.
- Uploaded files are stored under `backend/uploads/`.
- Use strong `SECRET_KEY` and HTTPS in production.
