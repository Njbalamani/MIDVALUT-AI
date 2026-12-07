import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { PageHeader, Empty } from '../components/ui';
import { useAuth } from '../context/AuthContext';

export default function OrganizationsPage() {
  const { user } = useAuth();
  const [orgs, setOrgs] = useState<any[]>([]);
  const [form, setForm] = useState({ name:'', org_type:'hospital', address:'', contact_email:'', phone:'' });
  const [err, setErr] = useState('');
  const canCreate = user?.role === 'Super Admin';
  const load = ()=> api.get('/organizations').then(setOrgs).catch(e=>setErr(e.message));
  useEffect(()=>{ load(); },[]);
  const submit = async (e: React.FormEvent) => { e.preventDefault(); setErr(''); try { await api.post('/organizations', form); setForm({ name:'', org_type:'hospital', address:'', contact_email:'', phone:'' }); load(); } catch(e:any){ setErr(e.message); } };
  return (
    <div>
      <PageHeader title="Organizations" subtitle="Healthcare organizations registered for interoperability and record exchange." />
      {err && <div className="mb-4 p-3 bg-red-50 text-red-700 rounded-lg text-sm">{err}</div>}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        {canCreate && <div className="card p-5">
          <h3 className="font-semibold text-navy-900 mb-4">Add Organization</h3>
          <form onSubmit={submit} className="space-y-3">
            <div><label className="label">Name</label><input className="input" value={form.name} onChange={e=>setForm({...form,name:e.target.value})} required /></div>
            <div><label className="label">Type</label><select className="input" value={form.org_type} onChange={e=>setForm({...form,org_type:e.target.value})}><option value="hospital">Hospital</option><option value="clinic">Clinic</option><option value="lab">Laboratory</option><option value="pharmacy">Pharmacy</option></select></div>
            <div><label className="label">Address</label><input className="input" value={form.address} onChange={e=>setForm({...form,address:e.target.value})} /></div>
            <div><label className="label">Contact Email</label><input className="input" type="email" value={form.contact_email} onChange={e=>setForm({...form,contact_email:e.target.value})} /></div>
            <div><label className="label">Phone</label><input className="input" value={form.phone} onChange={e=>setForm({...form,phone:e.target.value})} /></div>
            <button className="btn-primary" type="submit">Create Organization</button>
          </form>
        </div>}
        <div className={`card p-5 ${canCreate ? 'xl:col-span-2' : 'xl:col-span-3'}`}>
          <h3 className="font-semibold text-navy-900 mb-4">Registered Organizations</h3>
          <div className="table-wrap"><table><thead><tr><th>Name</th><th>Type</th><th>Contact</th><th>FHIR ID</th></tr></thead><tbody>
            {orgs.length===0 ? <tr><td colSpan={4}><Empty text="No organizations."/></td></tr> : orgs.map((o:any)=>(<tr key={o.id}><td className="font-medium text-navy-900">{o.name}</td><td className="capitalize">{o.org_type}</td><td><div>{o.contact_email||'-'}</div><div className="text-xs text-slate-500">{o.phone||''}</div></td><td className="text-xs text-slate-500">{o.fhir_id||'-'}</td></tr>))}
          </tbody></table></div>
        </div>
      </div>
    </div>
  );
}
