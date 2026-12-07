import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api/client';
import { PageHeader, Empty } from '../components/ui';
import { Plus, Search, Eye } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function PatientsPage() {
  const { user } = useAuth();
  const [patients, setPatients] = useState<any[]>([]);
  const [q, setQ] = useState('');
  const [loading, setLoading] = useState(true);
  const [show, setShow] = useState(false);
  const [err, setErr] = useState('');
  const [orgs, setOrgs] = useState<any[]>([]);
  const [form, setForm] = useState<any>({ mrn:'', first_name:'', last_name:'', dob:'', gender:'female', phone:'', email:'', address:'', blood_type:'', emergency_contact_name:'', emergency_contact_phone:'', organization_id: user?.organization_id || '' });

  const load = () => { setLoading(true); api.get(`/patients${q ? `?q=${encodeURIComponent(q)}` : ''}`).then(setPatients).catch(e=>setErr(e.message)).finally(()=>setLoading(false)); };
  useEffect(() => { load(); }, []);
  useEffect(() => { api.get('/organizations').then(setOrgs).catch(()=>{}); }, []);
  const search = (e: React.FormEvent) => { e.preventDefault(); load(); };

  const submit = async (e: React.FormEvent) => {
    e.preventDefault(); setErr('');
    try {
      const payload = { ...form, organization_id: Number(form.organization_id || user?.organization_id) };
      await api.post('/patients', payload);
      setShow(false); setForm({ ...form, mrn:'', first_name:'', last_name:'', dob:'', email:'', phone:'' });
      load();
    } catch (e: any) { setErr(e.message); }
  };

  const canCreate = ['Super Admin','Hospital Admin','Medical Records Officer'].includes(user?.role || '');

  return (
    <div>
      <PageHeader title="Patient Directory" subtitle="Manage and access patient records across authorized organizations." action={canCreate && <button className="btn-primary" onClick={()=>setShow(v=>!v)}><Plus size={16}/>Register Patient</button>} />
      {err && <div className="mb-4 p-3 bg-red-50 text-red-700 text-sm rounded-lg border border-red-100">{err}</div>}
      {show && (
        <div className="card p-5 mb-6">
          <h3 className="font-semibold text-navy-900 mb-4">Register New Patient</h3>
          <form onSubmit={submit} className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div><label className="label">MRN</label><input className="input" value={form.mrn} onChange={e=>setForm({...form,mrn:e.target.value})} required /></div>
            <div><label className="label">First Name</label><input className="input" value={form.first_name} onChange={e=>setForm({...form,first_name:e.target.value})} required /></div>
            <div><label className="label">Last Name</label><input className="input" value={form.last_name} onChange={e=>setForm({...form,last_name:e.target.value})} required /></div>
            <div><label className="label">Date of Birth</label><input className="input" type="date" value={form.dob} onChange={e=>setForm({...form,dob:e.target.value})} required /></div>
            <div><label className="label">Gender</label><select className="input" value={form.gender} onChange={e=>setForm({...form,gender:e.target.value})}><option>female</option><option>male</option><option>other</option><option>unknown</option></select></div>
            <div><label className="label">Blood Type</label><input className="input" value={form.blood_type} onChange={e=>setForm({...form,blood_type:e.target.value})} /></div>
            <div><label className="label">Phone</label><input className="input" value={form.phone} onChange={e=>setForm({...form,phone:e.target.value})} /></div>
            <div><label className="label">Email</label><input className="input" type="email" value={form.email} onChange={e=>setForm({...form,email:e.target.value})} /></div>
            <div><label className="label">Organization</label>
              <select className="input" value={form.organization_id} onChange={e=>setForm({...form,organization_id:e.target.value})} required>
                <option value="">Select organization</option>
                {orgs.map((o:any)=><option key={o.id} value={o.id}>{o.name}</option>)}
              </select>
            </div>
            <div className="md:col-span-2"><label className="label">Address</label><input className="input" value={form.address} onChange={e=>setForm({...form,address:e.target.value})} /></div>
            <div><label className="label">Emergency Contact</label><input className="input" value={form.emergency_contact_name} onChange={e=>setForm({...form,emergency_contact_name:e.target.value})} /></div>
            <div><label className="label">Emergency Phone</label><input className="input" value={form.emergency_contact_phone} onChange={e=>setForm({...form,emergency_contact_phone:e.target.value})} /></div>
            <div className="md:col-span-3 flex gap-2"><button className="btn-primary" type="submit">Save Patient</button><button type="button" className="btn-secondary" onClick={()=>setShow(false)}>Cancel</button></div>
          </form>
        </div>
      )}

      <div className="card">
        <div className="p-4 border-b border-slate-200 flex flex-col sm:flex-row gap-3 sm:items-center justify-between">
          <form onSubmit={search} className="flex gap-2 w-full sm:max-w-md">
            <div className="relative flex-1">
              <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
              <input className="input pl-9" placeholder="Search by name or MRN..." value={q} onChange={e=>setQ(e.target.value)} />
            </div>
            <button className="btn-secondary" type="submit">Search</button>
          </form>
          <div className="text-sm text-slate-500">{patients.length} patient(s)</div>
        </div>
        <div className="table-wrap">
          <table>
            <thead><tr><th>MRN</th><th>Name</th><th>DOB</th><th>Gender</th><th>Organization</th><th>Contact</th><th></th></tr></thead>
            <tbody>
              {loading && <tr><td colSpan={7} className="py-8 text-center text-slate-500">Loading...</td></tr>}
              {!loading && patients.length === 0 && <tr><td colSpan={7}><Empty text="No patients found." /></td></tr>}
              {patients.map(p => (
                <tr key={p.id} className="hover:bg-slate-50">
                  <td className="font-medium text-navy-900">{p.mrn}</td>
                  <td>{p.first_name} {p.last_name}</td>
                  <td>{p.dob}</td>
                  <td className="capitalize">{p.gender || '-'}</td>
                  <td>{orgs.find((o:any)=>o.id===p.organization_id)?.name || `Org #${p.organization_id}`}</td>
                  <td className="text-slate-500">{p.phone || p.email || '-'}</td>
                  <td><Link to={`/patients/${p.id}`} className="inline-flex items-center gap-1 text-teal-700 hover:text-teal-800 font-medium text-sm"><Eye size={15}/>View</Link></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
