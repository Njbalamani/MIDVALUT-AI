import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { PageHeader, Empty } from '../components/ui';

export default function FhirPage() {
  const [patients, setPatients] = useState<any[]>([]);
  const [selected, setSelected] = useState('');
  const [bundle, setBundle] = useState<any>(null);
  const [importText, setImportText] = useState('{\n  "resourceType": "Patient",\n  "id": "example-import-1",\n  "name": [{"family": "Doe", "given": ["Jane"]}],\n  "gender": "female",\n  "birthDate": "1992-05-10"\n}');
  const [validateText, setValidateText] = useState('');
  const [result, setResult] = useState<any>(null);
  const [err, setErr] = useState('');

  useEffect(()=>{ api.get('/patients').then(p=>{ setPatients(p); if(p[0]) setSelected(String(p[0].id)); }).catch(e=>setErr(e.message)); },[]);

  const exportPatient = async () => {
    setErr(''); setResult(null);
    try { const b = await api.get(`/fhir/patient/${selected}/export`); setBundle(b); }
    catch(e:any){ setErr(e.message); }
  };
  const doValidate = async () => {
    setErr(''); setResult(null);
    try { const payload = JSON.parse(validateText || importText); const r = await api.post('/fhir/validate', payload); setResult(r); }
    catch(e:any){ setErr(e.message); }
  };
  const doImport = async () => {
    setErr(''); setResult(null);
    try { const payload = JSON.parse(importText); const r = await api.post('/fhir/import', payload); setResult(r); }
    catch(e:any){ setErr(e.message); }
  };

  return (
    <div>
      <PageHeader title="FHIR Interoperability" subtitle="Export, validate, and import FHIR R4-compatible resources (Patient, Encounter, Observation, Condition, MedicationRequest, DiagnosticReport, DocumentReference)." />
      {err && <div className="mb-4 p-3 bg-red-50 text-red-700 rounded-lg text-sm">{err}</div>}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="card p-5">
          <h3 className="font-semibold text-navy-900 mb-4">Export Patient Bundle</h3>
          <label className="label">Patient</label>
          <div className="flex gap-2 mb-4">
            <select className="input" value={selected} onChange={e=>setSelected(e.target.value)}>
              {patients.map(p=><option key={p.id} value={p.id}>{p.mrn} - {p.first_name} {p.last_name}</option>)}
            </select>
            <button className="btn-primary" onClick={exportPatient}>Export</button>
          </div>
          <label className="label">FHIR Bundle (JSON)</label>
          <textarea className="input min-h-[360px] font-mono text-xs" readOnly value={bundle ? JSON.stringify(bundle, null, 2) : 'Export a patient to see the FHIR Bundle.'} />
        </div>
        <div className="card p-5">
          <h3 className="font-semibold text-navy-900 mb-4">Validate / Import FHIR Resource</h3>
          <label className="label">Resource JSON (single resource or Bundle)</label>
          <textarea className="input min-h-[280px] font-mono text-xs" value={importText} onChange={e=>setImportText(e.target.value)} />
          <div className="flex gap-2 mt-3">
            <button className="btn-secondary" onClick={doValidate}>Validate</button>
            <button className="btn-primary" onClick={doImport}>Import</button>
          </div>
          <div className="mt-4">
            <label className="label">Result</label>
            <pre className="bg-slate-50 border border-slate-200 rounded-lg p-3 text-xs overflow-auto min-h-[100px]">{result ? JSON.stringify(result, null, 2) : 'No result yet.'}</pre>
          </div>
        </div>
      </div>
      <div className="card p-5 mt-6">
        <h3 className="font-semibold text-navy-900 mb-2">Supported FHIR R4 Resources</h3>
        <div className="flex flex-wrap gap-2">
          {['Patient','Practitioner','Organization','Encounter','Observation','Condition','MedicationRequest','DiagnosticReport','DocumentReference'].map(r=><span key={r} className="px-3 py-1 rounded-full bg-teal-50 text-teal-700 text-sm font-medium border border-teal-100">{r}</span>)}
        </div>
      </div>
    </div>
  );
}
