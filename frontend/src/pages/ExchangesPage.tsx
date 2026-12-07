import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { PageHeader, Badge, Empty } from '../components/ui';
import { useAuth } from '../context/AuthContext';

export default function ExchangesPage() {
  const { user } = useAuth();
  const [exchanges, setExchanges] = useState<any[]>([]);
  const [patients, setPatients] = useState<any[]>([]);
  const [orgs, setOrgs] = useState<any[]>([]);
  const [form, setForm] = useState({ patient_id:'', requesting_org_id:'', target_org_id:'', reason:'' });
  const [err, setErr] = useState(''); const [msg, setMsg] = useState('');
  const canCreate = ['Super Admin','Hospital Admin','Doctor','Medical Records Officer'].includes(user?.role||'');
  const load = ()=> api.get('/exchanges').then(setExchanges).catch(e=>setErr(e.message));
  useEffect(()=>{ load(); api.get('/patients').then(setPatients).catch(()=>{}); api.get('/organizations').then(setOrgs).catch(()=>{}); },[]);
  useEffect(()=>{ if(user?.organization_id) setForm(f=>({...f, requesting_org_id: String(user.organization_id)})); },[user]);
  const submit = async (e: React.FormEvent) => { e.preventDefault(); setErr(''); setMsg(''); try { await api.post('/exchanges', { ...form, patient_id:Number(form.patient_id), requesting_org_id:Number(form.requesting_org_id), target_org_id:Number(form.target_org_id) }); setMsg('Exchange request created.'); load(); } catch(e:any){ setErr(e.message); } };
  const resolve = async (id:number, status:string) => { setErr(''); try { await api.post(`/exchanges/${id}/resolve`, { status }); load(); } catch(e:any){ setErr(e.message); } };
  const orgName = (id:number)=> orgs.find((o:any)=>o.id===id)?.name || `Org #${id}`;
  const patientName = (id:number)=> { const p = patients.find((x:any)=>x.id===id); return p ? `${p.first_name} ${p.last_name} (${p.mrn})` : `Patient #${id}`; };

  return (
    <div>
      <PageHeader title="Record Exchange" subtitle="Request and manage secure patient record exchanges between registered organizations." />
      {err && <div className="mb-4 p-3 bg-red-50 text-red-700 rounded-lg text-sm">{err}</div>}
      {msg && <div className="mb-4 p-3 bg-green-50 text-green-700 rounded-lg text-sm">{msg}</div>}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="card p-5">
          <h3 className="font-semibold text-navy-900 mb-4">New Exchange Request</h3>
          {!canCreate ? <div className="text-sm text-slate-500">No permission to create requests.</div> :
          <form onSubmit={submit} className="space-y-3">
            <div><label className="label">Patient</label><select className="input" value={form.patient_id} onChange={e=>setForm({...form,patient_id:e.target.value})} required><option value="">Select patient</option>{patients.map((p:any)=><option key={p.id} value={p.id}>{p.mrn} - {p.first_name} {p.last_name}</option>)}</select></div>
            <div><label className="label">Requesting Organization</label><select className="input" value={form.requesting_org_id} onChange={e=>setForm({...form,requesting_org_id:e.target.value})} required><option value="">Select</option>{orgs.map((o:any)=><option key={o.id} value={o.id}>{o.name}</option>)}</select></div>
            <div><label className="label">Target (Record Owner) Organization</label><select className="input" value={form.target_org_id} onChange={e=>setForm({...form,target_org_id:e.target.value})} required><option value="">Select</option>{orgs.map((o:any)=><option key={o.id} value={o.id}>{o.name}</option>)}</select></div>
            <div><label className="label">Reason</label><textarea className="input min-h-[90px]" value={form.reason} onChange={e=>setForm({...form,reason:e.target.value})} /></div>
            <div className="text-xs text-slate-500">An active patient consent for the requesting organization is required.</div>
            <button className="btn-primary" type="submit">Submit Request</button>
          </form>}
        </div>
        <div className="card p-5 xl:col-span-2">
          <h3 className="font-semibold text-navy-900 mb-4">Exchange Requests</h3>
          <div className="table-wrap"><table><thead><tr><th>Patient</th><th>From</th><th>To</th><th>Status</th><th>Created</th><th>Action</th></tr></thead><tbody>
            {exchanges.length===0 ? <tr><td colSpan={6}><Empty text="No exchange requests." /></td></tr> : exchanges.map((x:any)=> (
              <tr key={x.id}>
                <td><div className="font-medium">{patientName(x.patient_id)}</div><div className="text-xs text-slate-500">{x.reason||''}</div></td>
                <td>{orgName(x.requesting_org_id)}</td>
                <td>{orgName(x.target_org_id)}</td>
                <td><Badge status={x.status} /></td>
                <td className="text-xs text-slate-500">{x.created_at?new Date(x.created_at).toLocaleString():''}</td>
                <td>{x.status==='pending' && (user?.role==='Super Admin' || user?.organization_id===x.target_org_id) ? <div className="flex gap-2"><button className="text-xs px-2 py-1 rounded bg-green-100 text-green-700" onClick={()=>resolve(x.id,'approved')}>Approve</button><button className="text-xs px-2 py-1 rounded bg-red-100 text-red-700" onClick={()=>resolve(x.id,'rejected')}>Reject</button></div> : <span className="text-xs text-slate-400">-</span>}</td>
              </tr>
            ))}
          </tbody></table></div>
        </div>
      </div>
    </div>
  );
}
