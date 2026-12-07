# Database Schema

## ER Diagram

```mermaid
erDiagram
    ORGANIZATIONS ||--o{ USERS : has
    ROLES ||--o{ USERS : assigns
    ROLES ||--o{ ROLE_PERMISSIONS : has
    PERMISSIONS ||--o{ ROLE_PERMISSIONS : grants
    ORGANIZATIONS ||--o{ PATIENTS : owns
    ORGANIZATIONS ||--o{ PRACTITIONERS : employs
    USERS ||--o{ REFRESH_TOKENS : has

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
    ORGANIZATIONS ||--o{ RECORD_EXCHANGE_REQUESTS : requests
    ORGANIZATIONS ||--o{ RECORD_EXCHANGE_REQUESTS : targets
    USERS ||--o{ AUDIT_LOGS : performs
    USERS ||--o{ SECURITY_EVENTS : generates
    PATIENTS ||--o{ FHIR_RESOURCES : maps
```

## Main Tables

- **roles / permissions / role_permissions**: RBAC model.
- **organizations**: hospitals/clinics/labs; FHIR Organization mapping.
- **users**: accounts, hashed password, role, org, lockout/MFA fields.
- **refresh_tokens**: revocable refresh tokens.
- **patients**: demographics, MRN, emergency contact, org ownership, FHIR id.
- **practitioners**: clinician identity linked to user/org.
- **encounters**: visits/consultations.
- **medical_records**: clinical notes/records.
- **conditions / allergies / observations / medications / diagnostic_reports**: clinical data.
- **medical_documents**: uploaded source file metadata.
- **document_processing_jobs**: OCR text, summary, entities, classification, confidence, status.
- **patient_consents**: consent scope/status/expiry/grantor/grantee org.
- **record_exchange_requests**: cross-org request workflow and resolution.
- **audit_logs**: immutable access/change trail (app-enforced).
- **security_events**: login/lockout/security events.
- **fhir_resources**: stored FHIR resource JSON, type/id/version/source mapping.

## Constraints & Indexes

- Unique: user email, role name, organization name, patient MRN, FHIR IDs where applicable, refresh token.
- FKs enforce relationships (patient->org, records->patient, docs->patient/org/user, etc.).
- Indexed: emails, MRNs, FHIR IDs, audit timestamps, patient/org references.
