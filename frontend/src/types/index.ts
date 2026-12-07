export type User = {
  id: number;
  email: string;
  full_name: string;
  role: string;
  organization_id: number | null;
  organization_name: string | null;
  is_active: boolean;
  mfa_enabled: boolean;
};

export type Patient = {
  id: number; mrn: string; first_name: string; last_name: string; dob: string;
  gender?: string; phone?: string; email?: string; address?: string;
  emergency_contact_name?: string; emergency_contact_phone?: string; blood_type?: string;
  organization_id: number; fhir_id?: string; created_at?: string;
};
