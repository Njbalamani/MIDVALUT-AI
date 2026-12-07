from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import date, datetime

class OrganizationBase(BaseModel):
    name: str
    org_type: str = "hospital"
    address: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    phone: Optional[str] = None

class OrganizationCreate(OrganizationBase): pass
class OrganizationOut(OrganizationBase):
    id: int
    fhir_id: Optional[str] = None
    created_at: datetime
    class Config: from_attributes = True

class PatientBase(BaseModel):
    mrn: str
    first_name: str
    last_name: str
    dob: date
    gender: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    address: Optional[str] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    blood_type: Optional[str] = None
    organization_id: int

class PatientCreate(PatientBase): pass
class PatientUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    address: Optional[str] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    blood_type: Optional[str] = None

class PatientOut(PatientBase):
    id: int
    fhir_id: Optional[str] = None
    created_at: datetime
    class Config: from_attributes = True

class EncounterCreate(BaseModel):
    patient_id: int
    practitioner_id: Optional[int] = None
    organization_id: int
    encounter_type: str = "consultation"
    status: str = "finished"
    reason: Optional[str] = None
    notes: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

class EncounterOut(EncounterCreate):
    id: int
    fhir_id: Optional[str] = None
    class Config: from_attributes = True

class MedicalRecordCreate(BaseModel):
    patient_id: int
    encounter_id: Optional[int] = None
    organization_id: int
    record_type: str = "progress_note"
    title: str
    content: Optional[str] = None

class MedicalRecordOut(MedicalRecordCreate):
    id: int
    created_by: Optional[int] = None
    created_at: datetime
    fhir_id: Optional[str] = None
    class Config: from_attributes = True

class ConditionCreate(BaseModel):
    patient_id: int
    code: Optional[str] = None
    name: str
    clinical_status: str = "active"
    notes: Optional[str] = None

class ConditionOut(ConditionCreate):
    id: int
    fhir_id: Optional[str] = None
    class Config: from_attributes = True

class AllergyCreate(BaseModel):
    patient_id: int
    substance: str
    reaction: Optional[str] = None
    severity: Optional[str] = None

class AllergyOut(AllergyCreate):
    id: int
    recorded_at: datetime
    class Config: from_attributes = True

class ObservationCreate(BaseModel):
    patient_id: int
    encounter_id: Optional[int] = None
    code: Optional[str] = None
    display: str
    value: Optional[str] = None
    unit: Optional[str] = None

class ObservationOut(ObservationCreate):
    id: int
    effective_at: datetime
    fhir_id: Optional[str] = None
    class Config: from_attributes = True

class MedicationCreate(BaseModel):
    patient_id: int
    name: str
    dosage: Optional[str] = None
    status: str = "active"
    prescribed_by: Optional[str] = None

class MedicationOut(MedicationCreate):
    id: int
    fhir_id: Optional[str] = None
    class Config: from_attributes = True

class DiagnosticReportCreate(BaseModel):
    patient_id: int
    encounter_id: Optional[int] = None
    code: Optional[str] = None
    title: str
    conclusion: Optional[str] = None
    status: str = "final"

class DiagnosticReportOut(DiagnosticReportCreate):
    id: int
    issued_at: datetime
    fhir_id: Optional[str] = None
    class Config: from_attributes = True

class ConsentCreate(BaseModel):
    patient_id: int
    granted_to_org_id: int
    scope: str = "records_read"
    purpose: Optional[str] = None
    expires_at: Optional[datetime] = None

class ConsentOut(ConsentCreate):
    id: int
    status: str
    granted_at: datetime
    revoked_at: Optional[datetime] = None
    class Config: from_attributes = True

class ExchangeCreate(BaseModel):
    patient_id: int
    requesting_org_id: int
    target_org_id: int
    reason: Optional[str] = None

class ExchangeOut(ExchangeCreate):
    id: int
    requested_by: int
    status: str
    response_notes: Optional[str] = None
    created_at: datetime
    resolved_at: Optional[datetime] = None
    class Config: from_attributes = True

class ExchangeResolve(BaseModel):
    status: str  # approved/rejected
    response_notes: Optional[str] = None
