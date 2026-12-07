# API Documentation

Base URL: `http://localhost:8000/api/v1`
Auth: `Authorization: Bearer <access_token>` (except login/refresh).

## Auth
- `POST /auth/login` — body `{email,password}` -> `{access_token, refresh_token}`. Tracks login success/failure; locks after repeated failures.
- `POST /auth/refresh` — body `{refresh_token}` -> rotated tokens.
- `POST /auth/logout` — revoke refresh token.
- `GET /auth/me` — current user profile.

## Users & Organizations
- `GET /users` (Super/Hospital Admin)
- `POST /users` (Super/Hospital Admin)
- `PATCH /users/{id}` (Super/Hospital Admin)
- `GET /organizations`
- `POST /organizations` (Super Admin)

## Patients & Clinical
- `GET /patients?q=`
- `POST /patients`
- `GET /patients/{id}`
- `PATCH /patients/{id}`
- `GET /patients/{id}/encounters` | `POST /encounters`
- `GET /patients/{id}/records` | `POST /records`
- `GET /patients/{id}/conditions` | `POST /conditions`
- `GET /patients/{id}/allergies` | `POST /allergies`
- `GET /patients/{id}/observations` | `POST /observations`
- `GET /patients/{id}/medications` | `POST /medications`
- `GET /patients/{id}/diagnostic-reports` | `POST /diagnostic-reports`
- `GET /patients/{id}/timeline` — aggregated timeline.

## Documents (AI Pipeline)
- `POST /documents/upload` (multipart: `patient_id`, `file`) — validates type/size, stores file, runs processing, returns status.
- `GET /patients/{id}/documents` — list with summary/entities/status.
- `GET /documents/{id}` — detail (includes OCR text/summary/entities).
- `GET /documents/{id}/download` — downloads original source file (audited).

## FHIR R4 Interoperability
- `GET /fhir/patient/{id}/export` — FHIR Bundle for patient.
- `POST /fhir/validate` — validates resource structure/required fields.
- `POST /fhir/import` — imports a resource or Bundle.
- `GET /fhir/resources?resource_type=&patient_id=` — stored resource mappings.

## Consent & Exchange
- `GET /consents?patient_id=`
- `POST /consents`
- `POST /consents/{id}/revoke`
- `GET /exchanges`
- `POST /exchanges` (requires active consent for requesting org)
- `POST /exchanges/{id}/resolve` (approve/reject by target org/admin)

## Audit & Dashboard
- `GET /audit-logs?action=&patient_id=&user_id=` (admin/MRO)
- `GET /security-events` (admin)
- `GET /dashboard/stats` — real DB-aggregated metrics.

## Errors
Standard FastAPI errors: `400` validation/business rule, `401` unauthenticated, `403` forbidden, `404` not found, `429` rate limited.
