import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { PageHeader, Badge, Empty } from '../components/ui';
import { useAuth } from '../context/AuthContext';

export default function RecordsPage() {
  const { user } = useAuth();
  const [patients, setPatients] = useState<any[]>([]);
  const [selected, setSelected] = useState('');
  const [records, setRecords] = useState<any[]>([]);
  const [encounters, setEncounters] = useState<any[]>([]);
  const [err, setErr] = useState('');
  const [form, setForm] = useState({ record_type:'progress_note', title:'', content:'', encounter_id:'' });
  const canCreate = ['Super Admin','Hospital Admin','Doctor','Nurse','Medical Records Officer'].includes(user?.role||'');

  useEffect(()=>{ api.get('/patients').then((p)=>{ setPatients(p); if(p[0]) setSelected(String(p[0].id)); }).catch(e=>setErr(e.message)); },[]);
  useEffect(()=>{ if(!selected) return; api.get(`/patients/${selected}/records`).then(setRecords).catch(e=>setErr(e.message)); api.get(`/patients/${selected}/encounters`).then(setEncounters).catch(()=>{}); },[selected]);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault(); setErr('');
    const p = patients.find(x=>String(x.id)===selected);
    if(!p) return;
    try {
      await api.post('/records', { patient_id: p.id, organization_id: p.organization_id, record_type: form.record_type, title: form.title, content: form.content, encounter_id: form.encounter_id ? Number(form.encounter_id) : null });
      setForm({ record_type:'progress_note', title:'', content:'', encounter_id:'' });
      setRecords(await api.get(`/patients/${selected}/records`));
    } catch (e:any) { setErr(e.message); }
  };

  return (
    <div>
      <PageHeader title="Medical Records" subtitle="Create and review clinical records by patient." />
      {err && <div className="mb-4 p-3 bg-red-50 text-red-700 rounded-lg text-sm">{err}</div>}
      <div className="card p-4 mb-6 flex flex-col sm:flex-row gap-3 sm:items-end">
        <div className="flex-1">
          <label className="label">Patient</label>
          <select className="input" value={selected} onChange={e=>setSelected(e.target.value)}>
            {patients.map(p=><option key={p.id} value={p.id}>{p.mrn} - {p.first_name} {p.last_name}</option>)}
          </select>
        </div>
        <div className="text-sm text-slate-500">{records.length} record(s)</div>
      </div>
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="card p-5 xl:col-span-1">
          <h3 className="font-semibold text-navy-900 mb-4">New Record</h3>
          {!canCreate ? <div className="text-sm text-slate-500">Your role does not have record creation access.</div> :
          <form onSubmit={submit} className="space-y-3">
            <div><label className="label">Type</label><select className="input" value={form.record_type} onChange={e=>setForm({...form,record_type:e.target.value})}><option value="progress_note">Progress Note</option><option value="consultation">Consultation</option><option value="lab_result">Lab Result</option><option value="discharge_summary">Discharge Summary</option></select></div>
            <div><label className="label">Encounter (optional)</label><select className="input" value={form.encounter_id} onChange={e=>setForm({...form,encounter_id:e.target.value})}><option value="">None</option>{encounters.map((en:any)=><option key={en.id} value={en.id}>#{en.id} {en.encounter_type} ({en.start_time?new Date(en.start_time).toLocaleDateString():''})</option>)}</select></div>
            <div><label className="label">Title</label><input className="input" value={form.title} onChange={e=>setForm({...form,title:e.target.value})} required /></div>
            <div><label className="label">Content</label><textarea className="input min-h-[140px]" value={form.content} onChange={e=>setForm({...form,content:e.target.value})} /></div>
            <button className="btn-primary" type="submit">Save Record</button>
          </form>}
        </div>
        <div className="card p-5 xl:col-span-2">
          <h3 className="font-semibold text-navy-900 mb-4">Record History</h3>
          <div className="space-y-3">
            {records.length===0 ? <Empty text="No records for this patient." /> : records.map((r:any)=>(
              <div key={r.id} className="p-4 border border-slate-200 rounded-lg">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <div className="font-semibold text-navy-900">{r.title}</div>
                    <div className="text-xs text-slate-500 mt-1">{new Date(r.created_at).toLocaleString()} · Record #{r.id}</div>
                  </div>
                  <Badge status={r.record_type} />
                </div>
                <p className="text-sm text-slate-700 mt-2 whitespace-pre-wrap">{r.content || '-'}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
