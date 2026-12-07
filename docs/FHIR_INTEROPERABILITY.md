# FHIR Interoperability

MedVault AI supports HL7 FHIR R4-compatible JSON resources for core clinical exchange.

## Supported Resources

- Patient
- Practitioner
- Organization
- Encounter
- Observation
- Condition
- MedicationRequest
- DiagnosticReport
- DocumentReference

## Capabilities

- **Export:** `GET /api/v1/fhir/patient/{id}/export` returns a FHIR `Bundle` (collection) containing the patient and related clinical resources.
- **Validate:** `POST /api/v1/fhir/validate` checks required fields and supported resource types.
- **Import:** `POST /api/v1/fhir/import` accepts a single resource or Bundle. Patient resources are mapped into internal patient records (or linked by identifier/MRN); other supported resources are stored as FHIR resource records with patient linkage when possible.
- **Mapping persistence:** exported/imported resources are stored in `fhir_resources` with `resource_type`, `fhir_id`, internal mapping, version, source, and JSON.

## Example: Patient Resource

```json
{
  "resourceType": "Patient",
  "id": "pat-example",
  "identifier": [{"system": "urn:medvault:mrn", "value": "MRN-1001"}],
  "name": [{"family": "Johnson", "given": ["Emily"]}],
  "gender": "female",
  "birthDate": "1985-04-12"
}
```

## Validation Rules (implemented)

- `resourceType` required and must be supported.
- `id` required.
- Patient: `name` required.
- Observation: `status`, `code` required.
- Condition: `code`, `subject` required.
- MedicationRequest: `status`, `intent` required.
- DiagnosticReport: `status`, `code` required.
- Encounter: `status` required.

## Notes

- This is an interoperability layer for the MedVault data model, not a full FHIR server implementation.
- For production, extend with profile-specific validation, terminology binding, and conformance/capability statements as needed.
