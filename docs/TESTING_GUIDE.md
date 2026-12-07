# Testing Guide

## Backend (pytest)

```powershell
cd D:\MidValut-AI\backend
.\.venv\Scripts\python.exe -m pytest -q
```

Covered by the included API integration tests:
- authentication + `/me`
- patient creation and record access (RBAC/org scoping)
- FHIR export/validation
- consent + exchange workflow enforcement
- audit log creation

## Manual smoke test

1. Start backend and frontend.
2. Login as `admin@medvault.local` / `Password123!`.
3. Confirm dashboard stats load (real DB values).
4. Create/view a patient and add a record.
5. Upload a document and confirm summary/status.
6. Export patient as FHIR bundle and validate/import a resource.
7. Create consent and an exchange request; approve it.
8. Check Audit Logs, Reports, and Notifications pages.

## Frontend build

```powershell
cd D:\MidValut-AI\frontend
npm run build
```
