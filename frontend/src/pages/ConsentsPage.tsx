import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { PageHeader, Badge, Empty } from '../components/ui';
import { useAuth } from '../context/AuthContext';

export default function ConsentsPage() {
  const { user } = useAuth();
  const [consents, setConsents] = useState<any[]>([]);
  const [patients, setPatients] = useState<any[]>([]);
  const [orgs, setOrgs] = useState<any[]>([]);
  const [form, setForm] = useState({ patient_id:'', granted_to_org_id:'', scope:'records_read', purpose:'', expires_at:'' });
  const [err, setErr] = useState('');
  const canManage = ['Super Admin','Hospital Admin','Medical Records Officer','Patient'].includes(user?.role||'');
  const load = ()=> api.get('/consents').then(setConsents).catch(e=>setErr(e.message));
  useEffect(()=>{ load(); api.get('/patients').then(setPatients).catch(()=>{}); api.get('/organizations').then(setOrgs).catch(()=>{}); },[]);
  const submit = async (e: React.FormEvent) => { e.preventDefault(); setErr(''); try { const payload:any = { ...form, patient_id:Number(form.patient_id), granted_to_org_id:Number(form.granted_to_org_id) }; if(!payload.expires_at) delete payload.expires_at; await api.post('/consents', payload); setForm({ ...form, purpose:'', expires_at:'' }); load(); } catch(e:any){ setErr(e.message); } };
  const revoke = async (id:number) => { if(!confirm('Revoke this consent?')) return; try { await api.post(`/consents/${id}/revoke`, {}); load(); } catch(e:any){ setErr(e.message); } };
  const orgName = (id:number)=> orgs.find((o:any)=>o.id===id)?.name || `Org #${id}`;
  const patientName = (id:number)=> { const p = patients.find((x:any)=>x.id===id); return p ? `${p.first_name} ${p.last_name} (${p.mrn})` : `Patient #${id}`; };
  return (
    <div>
      <PageHeader title="Consent Management" subtitle="Manage patient data-sharing consent and access permissions." />
      {err && <div className="mb-4 p-3 bg-red-50 text-red-700 rounded-lg text-sm">{err}</div>}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="card p-5">
          <h3 className="font-semibold text-navy-900 mb-4">Grant Consent</h3>
          {!canManage ? <div className="text-sm text-slate-500">No permission.</div> :
          <form onSubmit={submit} className="space-y-3">
            <div><label className="label">Patient</label><select className="input" value={form.patient_id} onChange={e=>setForm({...form,patient_id:e.target.value})} required><option value="">Select patient</option>{patients.map((p:any)=><option key={p.id} value={p.id}>{p.mrn} - {p.first_name} {p.last_name}</option>)}</select></div>
            <div><label className="label">Grant Access To Organization</label><select className="input" value={form.granted_to_org_id} onChange={e=>setForm({...form,granted_to_org_id:e.target.value})} required><option value="">Select organization</option>{orgs.map((o:any)=><option key={o.id} value={o.id}>{o.name}</option>)}</select></div>
            <div><label className="label">Scope</label><select className="input" value={form.scope} onChange={e=>setForm({...form,scope:e.target.value})}><option value="records_read">Records Read</option><option value="records_write">Records Write</option><option value="documents">Documents</option><option value="exchange">Exchange</option></select></div>
            <div><label className="label">Purpose</label><input className="input" value={form.purpose} onChange={e=>setForm({...form,purpose:e.target.value})} /></div>
            <div><label className="label">Expires At (optional)</label><input className="input" type="datetime-local" value={form.expires_at} onChange={e=>setForm({...form,expires_at:e.target.value})} /></div>
            <button className="btn-primary" type="submit">Grant Consent</button>
          </form>}
        </div>
        <div className="card p-5 xl:col-span-2">
          <h3 className="font-semibold text-navy-900 mb-4">Consent Records</h3>
          <div className="table-wrap"><table><thead><tr><th>Patient</th><th>Granted To</th><th>Scope</th><th>Status</th><th>Purpose</th><th>Action</th></tr></thead><tbody>
            {consents.length===0 ? <tr><td colSpan={6}><Empty text="No consents found." /></td></tr> : consents.map((c:any)=>(
              <tr key={c.id}><td>{patientName(c.patient_id)}</td><td>{orgName(c.granted_to_org_id)}</td><td>{c.scope}</td><td><Badge status={c.status} /></td><td>{c.purpose||'-'}</td><td>{c.status==='active' && canManage ? <button className="text-xs px-2 py-1 rounded bg-red-100 text-red-700" onClick={()=>revoke(c.id)}>Revoke</button> : <span className="text-xs text-slate-400">-</span>}</td></tr>
            ))}
          </tbody></table></div>
        </div>
      </div>
    </div>
  );
}
