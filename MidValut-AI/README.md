# MidValut-AI (MedVault AI)

**MidValut-AI** is a secure, production-oriented healthcare interoperability and intelligence platform for managing patient records, consent-aware data exchange, HL7 FHIR R4 interoperability, and AI-assisted medical document summarization.

> **Author / Maintainer:** N J Bala Manikantan  
> **Repository:** https://github.com/Njbalamani/MIDVALUT-AI  
> **Project Folder:** `MidValut-AI/` (full source code inside this folder)

---

## Table of Contents
- [Overview](#overview)
- [Key Features](#key-features)
- [Tech Stack](#tech-stack)
- [System Architecture](#system-architecture)
- [Application Flow](#application-flow)
- [Database ER Diagram](#database-er-diagram)
- [Project Structure](#project-structure)
- [Requirements](#requirements)
- [Installation & Setup (Windows PowerShell)](#installation--setup-windows-powershell)
- [Run the Application](#run-the-application)
- [Demo Credentials](#demo-credentials)
- [API Overview](#api-overview)
- [Security & Compliance Notes](#security--compliance-notes)
- [Testing](#testing)
- [Documentation](#documentation)
- [License](#license)

## Overview

MidValut-AI centralizes clinical information across authorized healthcare organizations. It provides role-based access, patient consent management, auditable record access, FHIR-based interoperability, and an AI-assisted document pipeline that extracts and summarizes uploaded medical documents.

**Important:** This platform is a healthcare information management system, **not** an autonomous diagnostic system. AI outputs are assistive summaries/extractions and must be reviewed by qualified clinicians. Demo/seed data is synthetic.

## Key Features

- **Authentication & RBAC:** JWT access/refresh tokens, bcrypt password hashing, account lockout, role-based permissions (Super Admin, Hospital Admin, Doctor, Nurse, Medical Records Officer, Patient), password change.
- **Patient Management:** registration, MRN, demographics, emergency contacts, allergies/conditions, consent tracking, full patient profile & timeline.
- **Electronic Health Records:** encounters, medical records, observations, medications, diagnostic reports, conditions, clinical history.
- **AI Document Intelligence:** upload PDF/image/text documents; extraction, classification, entity extraction, explainable summary with confidence/status; source document preserved (not a diagnosis).
- **FHIR R4 Interoperability:** export/import/validate FHIR resources (Patient, Practitioner, Organization, Encounter, Observation, Condition, MedicationRequest, DiagnosticReport, DocumentReference).
- **Consent & Privacy:** grant/revoke/expire consent, organization-level access permissions, consent-enforced cross-org access.
- **Record Exchange:** hospital-to-hospital exchange requests with approval workflow and tracking (for registered organizations).
- **Audit & Security:** immutable-style audit logs, security events, login monitoring, searchable audit trail, CSV export.
- **Analytics Dashboard:** real DB-driven metrics (patients, orgs, records, docs, processing stats, pending exchanges, recent activity, security events).
- **Notifications & Reports:** in-app notifications (document/exchange events) and patient summary reports.

## Tech Stack

| Layer | Technologies |
|---|---|
| Backend | Python 3.12+, FastAPI, SQLAlchemy 2.0, Pydantic, Alembic, python-jose (JWT), Passlib/bcrypt |
| Frontend | React, TypeScript, Vite, Tailwind CSS, Recharts, Lucide React |
| Database | PostgreSQL (production) / SQLite (local dev default) |
| Infra/Async | Redis, Celery-ready configuration, local object storage abstraction |
| Interop | HL7 FHIR R4 JSON resources |
| AI/Processing | Rule-based/extractive NLP pipeline (configurable OCR/LLM integration), pypdf |

## System Architecture

```mermaid
flowchart LR
    U[Authorized Users\nSuper Admin / Hospital Admin / Doctor / Nurse / MRO / Patient] --> FE[React + TypeScript Frontend\nVite + Tailwind]
    FE -->|HTTPS REST / JSON + JWT| API[FastAPI Backend]

    subgraph Backend Services
      API --> AUTH[Auth & RBAC\nJWT, Refresh, Lockout]
      API --> PAT[Patient & EHR Services]
      API --> DOC[Document Intelligence Pipeline\nExtract / Classify / Summarize]
      API --> FHIR[FHIR R4 Mapper\nValidate / Import / Export]
      API --> CONS[Consent & Exchange Workflow]
      API --> AUD[Audit & Security Logging]
      API --> REP[Reports & Notifications]
    end

    AUTH --> DB[(PostgreSQL / SQLite)]
    PAT --> DB
    DOC --> DB
    FHIR --> DB
    CONS --> DB
    AUD --> DB
    REP --> DB
    DOC --> STORE[(Secure Document Storage\nuploads/)]
    API -. optional async .-> Q[(Redis + Celery)]
```

## Application Flow

```mermaid
flowchart TD
    A[User Login] --> B{Authenticated?}
    B -- No --> A1[Log failure / lockout check] --> A
    B -- Yes --> C[JWT Access + Refresh Token]
    C --> D[Role-Based Dashboard]
    D --> E{Action}
    E --> P[Manage Patients / EHR]
    E --> UP[Upload Medical Document]
    E --> F[Export/Import/Validate FHIR]
    E --> X[Consent / Record Exchange]
    E --> R[Reports / Audit Review]

    UP --> UP1[Validate file type/size]
    UP1 --> UP2[Store source document]
    UP2 --> UP3[Extract text / classify / entities]
    UP3 --> UP4[Generate explainable summary\n(not a diagnosis)]
    UP4 --> UP5[Save job result + notify]

    X --> X1{Active consent?}
    X1 -- No --> X2[Deny / request blocked]
    X1 -- Yes --> X3[Create exchange request]
    X3 --> X4[Target org approves/rejects]
    X4 --> X5[Audit log + status update]

    P --> L[Audit Log Written]
    F --> L
    R --> L
    UP5 --> L
```

## Database ER Diagram

```mermaid
erDiagram
    ORGANIZATIONS ||--o{ USERS : has
    ROLES ||--o{ USERS : assigns
    ORGANIZATIONS ||--o{ PATIENTS : owns
    PATIENTS ||--o{ ENCOUNTERS : has
    PATIENTS ||--o{ MEDICAL_RECORDS : has
    PATIENTS ||--o{ CONDITIONS : has
    PATIENTS ||--o{ ALLERGIES : has
    PATIENTS ||--o{ OBSERVATIONS : has
    PATIENTS ||--o{ MEDICATIONS : has
    PATIENTS ||--o{ DIAGNOSTIC_REPORTS : has
    PATIENTS ||--o{ MEDICAL_DOCUMENTS : has
    MEDICAL_DOCUMENTS ||--|| DOCUMENT_PROCESSING_JOBS : processed_by
    PATIENTS ||--o{ PATIENT_CONSENTS : grants
    ORGANIZATIONS ||--o{ PATIENT_CONSENTS : receives
    PATIENTS ||--o{ RECORD_EXCHANGE_REQUESTS : subject
    USERS ||--o{ AUDIT_LOGS : performs
    USERS ||--o{ SECURITY_EVENTS : generates
    PATIENTS ||--o{ FHIR_RESOURCES : maps
    USERS ||--o{ NOTIFICATIONS : receives
```

## Project Structure

```text
MIDVALUT-AI/                         # GitHub repository (main)
├── README.md                        # Professional project README (this file)
├── LICENSE                          # MIT License (N J Bala Manikantan)
└── MidValut-AI/                     # Main project folder (full application)
    ├── README.md                    # Same professional README
    ├── LICENSE                      # MIT License (N J Bala Manikantan)
    ├── backend/                     # FastAPI backend
    │   ├── app/
    │   │   ├── api/v1/              # REST endpoints (auth, patients, fhir, docs, audit, etc.)
    │   │   ├── core/                # config, security (JWT/RBAC)
    │   │   ├── db/                  # SQLAlchemy session/base
    │   │   ├── models/              # ORM models
    │   │   ├── schemas/             # Pydantic schemas
    │   │   ├── services/            # audit, FHIR, document AI services
    │   │   └── tests/               # pytest API tests
    │   ├── alembic/                 # migration scaffold
    │   ├── requirements.txt
    │   ├── seed.py
    │   └── .env.example
    ├── frontend/                    # React + TypeScript frontend
    │   ├── src/
    │   │   ├── api/                 # API client
    │   │   ├── components/          # layout/UI
    │   │   ├── context/             # auth context
    │   │   ├── pages/               # app pages
    │   │   └── types/
    │   ├── package.json
    │   └── .env.example
    └── docs/                        # Architecture, DB, API, security, FHIR, testing guides
```

## Requirements

### System Requirements
- Python **3.12+**
- Node.js **20+** and npm
- Git
- (Optional) PostgreSQL 15+ and Redis 7+

### Backend Python Packages (install via `requirements.txt`)
- fastapi, uvicorn
- sqlalchemy, psycopg2-binary, alembic
- pydantic, pydantic-settings, email-validator
- python-jose[cryptography], passlib[bcrypt], bcrypt
- python-multipart, httpx, python-dateutil
- redis, celery
- pypdf, Pillow
- pytest, pytest-asyncio

### Frontend Packages (install via `package.json`)
- react, react-dom, react-router-dom
- recharts, lucide-react
- typescript, vite, tailwindcss, postcss, autoprefixer

## Installation & Setup (Windows PowerShell)

### 1. Clone the repository
```powershell
git clone https://github.com/Njbalamani/MIDVALUT-AI.git
cd MIDVALUT-AI\MidValut-AI
```

### 2. Backend setup
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

### 3. Frontend setup
```powershell
cd ..\frontend
npm install
Copy-Item .env.example .env
```

### 4. (Optional) PostgreSQL configuration
Edit `backend/.env`:
```env
DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/medvault
```
(Default is SQLite for local development: `sqlite:///./medvault.db`)

## Run the Application

### Start Backend (Terminal 1)
```powershell
cd MIDVALUT-AI\MidValut-AI\backend
.\.venv\Scripts\python.exe .\seed.py
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

### Start Frontend (Terminal 2)
```powershell
cd MIDVALUT-AI\MidValut-AI\frontend
npm run dev
```

### URLs
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- Swagger Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## Demo Credentials

All demo users use password: **`Password123!`** (synthetic seed data)

| Role | Email |
|---|---|
| Super Admin | `admin@medvault.local` |
| Hospital Admin | `hospital.admin@generalhospital.example` |
| Doctor | `dr.smith@generalhospital.example` |
| Nurse | `nurse.jane@generalhospital.example` |
| Medical Records Officer | `records@generalhospital.example` |
| Doctor (City Medical Center) | `dr.patel@citymedical.example` |

## API Overview

| Area | Examples |
|---|---|
| Auth | `POST /api/v1/auth/login`, `/refresh`, `/logout`, `GET /auth/me`, `POST /auth/change-password` |
| Patients/EHR | `/patients`, `/encounters`, `/records`, `/conditions`, `/observations`, `/medications`, `/diagnostic-reports` |
| Documents | `POST /documents/upload`, `GET /patients/{id}/documents`, `GET /documents/{id}/download` |
| FHIR R4 | `/fhir/patient/{id}/export`, `/fhir/validate`, `/fhir/import`, `/fhir/resources` |
| Consent/Exchange | `/consents`, `/consents/{id}/revoke`, `/exchanges`, `/exchanges/{id}/resolve` |
| Audit/Reports | `/audit-logs`, `/security-events`, `/dashboard/stats`, `/reports/patient-summary/{id}`, `/reports/audit-export` |
| Notifications | `/notifications`, `/notifications/{id}/read`, `/notifications/read-all` |

## Security & Compliance Notes

- RBAC + organization-level isolation and consent-enforced cross-org access.
- JWT auth, refresh-token rotation/revocation, bcrypt hashing, login lockout.
- Input validation (Pydantic), ORM parameterized queries, CORS config, rate limiting.
- Upload validation (type/size) and source-document preservation.
- Audit logs for sensitive actions and security event tracking.
- Use HTTPS, strong secrets, PostgreSQL, encrypted storage, and real OCR/LLM/MFA integrations for production.
- **No real PHI should be used without proper authorization and compliance controls.**

## Testing

```powershell
cd MIDVALUT-AI\MidValut-AI\backend
.\.venv\Scripts\python.exe -m pytest -q
```

Frontend build check:
```powershell
cd MIDVALUT-AI\MidValut-AI\frontend
npm run build
```

## Documentation

- [`MidValut-AI/docs/SYSTEM_ARCHITECTURE.md`](MidValut-AI/docs/SYSTEM_ARCHITECTURE.md)
- [`MidValut-AI/docs/DATABASE_SCHEMA.md`](MidValut-AI/docs/DATABASE_SCHEMA.md)
- [`MidValut-AI/docs/API_DOCUMENTATION.md`](MidValut-AI/docs/API_DOCUMENTATION.md)
- [`MidValut-AI/docs/SECURITY_DOCUMENTATION.md`](MidValut-AI/docs/SECURITY_DOCUMENTATION.md)
- [`MidValut-AI/docs/FHIR_INTEROPERABILITY.md`](MidValut-AI/docs/FHIR_INTEROPERABILITY.md)
- [`MidValut-AI/docs/INSTALLATION_GUIDE.md`](MidValut-AI/docs/INSTALLATION_GUIDE.md)
- [`MidValut-AI/docs/TESTING_GUIDE.md`](MidValut-AI/docs/TESTING_GUIDE.md)

## License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.

**Copyright (c) 7/12/2026 N J Bala Manikantan**


