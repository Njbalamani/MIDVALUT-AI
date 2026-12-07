# System Architecture

## Overview

MedVault AI is a two-tier web platform:

- **React SPA (frontend)** for clinical/admin workflows.
- **FastAPI (backend)** for business logic, security, interoperability, and data access.
- **Relational DB (SQLAlchemy models; PostgreSQL/SQLite)** for persistent records.
- **Local object storage abstraction** (`uploads/`) for medical documents.
- **Document intelligence pipeline** for extraction/classification/summarization.
- **FHIR service layer** for R4 resource mapping, validation, import/export.

## Architecture Diagram

```mermaid
flowchart LR
    U[Authorized Users\nAdmin/Doctor/Nurse/MRO/Patient] --> FE[React + TypeScript Frontend]
    FE -->|REST/JSON + JWT| API[FastAPI Backend]

    subgraph Backend
      API --> AUTH[Auth/RBAC\nJWT, lockout, refresh]
      API --> PAT[Patient & Clinical Services]
      API --> DOC[Document Intelligence Service]
      API --> FHIR[FHIR R4 Mapper/Validator]
      API --> CONS[Consent & Exchange Service]
      API --> AUD[Audit & Security Logging]
      API --> DASH[Analytics Queries]
    end

    PAT --> DB[(PostgreSQL / SQLite)]
    AUTH --> DB
    CONS --> DB
    AUD --> DB
    FHIR --> DB
    DASH --> DB
    DOC --> DB
    DOC --> FS[(Document Storage\nuploads/)]
    API -. optional .-> REDIS[(Redis/Celery Queue)]
```

## Backend Modules

| Module | Responsibility |
|---|---|
| `app/core` | config, security (JWT/passwords), dependencies |
| `app/models` | SQLAlchemy ORM models |
| `app/schemas` | Pydantic request/response schemas |
| `app/api/v1/endpoints` | REST endpoints |
| `app/services/audit.py` | audit/security event persistence |
| `app/services/document_ai.py` | upload processing, extraction, summary |
| `app/services/fhir.py` | FHIR mapping/validation/import/export |

## Key Design Decisions

- **RBAC + org scoping:** endpoints enforce role permissions and organization ownership; cross-org access requires active patient consent.
- **Auditability:** sensitive actions write audit records (view/create/download/exchange/consent/FHIR operations).
- **FHIR mapping:** internal entities map to FHIR R4 resources with stored resource JSON and IDs.
- **AI safety:** summaries are extractive/rule-based by default, labeled as non-diagnostic, and always reference the source document.
- **Configurable integrations:** OCR/LLM/queue can be plugged in; local fallback keeps system functional for development.
- **Dev ergonomics:** SQLite default for quick startup; PostgreSQL configured via `DATABASE_URL`.
