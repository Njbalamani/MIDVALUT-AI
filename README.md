# MidValut-AI

This repository contains the **MidValut-AI** project.

- **Project folder:** [`MidValut-AI/`](./MidValut-AI/)
- **Full documentation:** see [`MidValut-AI/README.md`](./MidValut-AI/README.md)

## Quick Start (Windows PowerShell)

```powershell
git clone https://github.com/Njbalamani/MIDVALUT-AI.git
cd MIDVALUT-AI\MidValut-AI
```

### Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe .\seed.py
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

### Frontend (new terminal)
```powershell
cd ..\frontend
npm install
Copy-Item .env.example .env
npm run dev
```

- Frontend: http://localhost:5173  
- Backend API/Docs: http://localhost:8000 / http://localhost:8000/docs

**Demo login:** `admin@medvault.local` / `Password123!`

> Full details (architecture diagrams, flow charts, API, security, testing, license) are in [`MidValut-AI/README.md`](./MidValut-AI/README.md).

---
**Author:** N J Bala Manikantan | **License:** MIT
