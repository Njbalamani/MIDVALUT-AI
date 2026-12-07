# Security Documentation

## Controls Implemented

- **Password hashing:** bcrypt via Passlib.
- **Authentication:** JWT access tokens + rotating refresh tokens; refresh revocation on logout/rotation.
- **Authorization:** RBAC (Super Admin, Hospital Admin, Doctor, Nurse, Medical Records Officer, Patient). Endpoint-level role checks.
- **Organization isolation:** users limited to their organization; Super Admin can view across orgs.
- **Consent enforcement:** cross-organization patient access allowed only with an active (non-expired/revoked) consent.
- **Account protection:** failed-login counting and automatic account lockout.
- **Audit logging:** sensitive actions recorded (auth, patient view/create, record/document actions, consent/exchange, FHIR import/export).
- **Security events:** login success/failure, lockout, blocked login.
- **Input validation:** Pydantic schemas, typed fields, constrained operations.
- **Upload safety:** extension allowlist, max file size limit, stored with generated names, org/patient-scoped paths.
- **Rate limiting:** in-app per-IP request limit middleware (configure `RATE_LIMIT_PER_MINUTE`).
- **CORS:** restricted origins via config.
- **Secrets/config:** environment-based settings (`.env`), no secrets hardcoded.
- **SQL safety:** SQLAlchemy ORM parameterized queries.

## MFA
The data model and settings include MFA flags/secret placeholder (`mfa_enabled`, `mfa_secret`, `MFA_ENABLED_DEFAULT`) to support TOTP integration. Production deployment should wire a TOTP verifier/enrollment flow and enforce MFA for privileged roles.

## Data Protection Notes

- Use TLS/HTTPS in deployment.
- Use PostgreSQL with encrypted storage/backups in production.
- Apply least-privilege DB credentials.
- Store documents in encrypted object storage for production; local storage is a dev abstraction.
- Never log PHI/secrets; audit details should avoid sensitive payloads.

## Compliance-oriented Practices (application-level)

- Access logging and security event trails.
- Consent-based sharing and explicit exchange workflow.
- Role-based minimum necessary access.
- Source-document preservation for AI outputs.

*This project provides technical controls but is not by itself a certified HIPAA/GDPR compliance program; organizational and operational controls are also required.*
