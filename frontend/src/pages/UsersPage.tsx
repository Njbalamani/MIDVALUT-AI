import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { PageHeader, Empty } from '../components/ui';
import { useAuth } from '../context/AuthContext';

export default function UsersPage() {
  const { user } = useAuth();
  const [users, setUsers] = useState<any[]>([]);
  const [orgs, setOrgs] = useState<any[]>([]);
  const [err, setErr] = useState('');
  const [form, setForm] = useState({ email:'', full_name:'', password:'Password123!', role:'Doctor', organization_id: user?.organization_id || '' });
  const canManage = ['Super Admin','Hospital Admin'].includes(user?.role||'');
  const load = ()=> { api.get('/users').then(setUsers).catch(e=>setErr(e.message)); api.get('/organizations').then(setOrgs).catch(()=>{}); };
  useEffect(()=>{ load(); },[]);
  const submit = async (e: React.FormEvent) => { e.preventDefault(); setErr(''); try { const payload:any = {...form, organization_id: form.organization_id ? Number(form.organization_id) : null}; await api.post('/users', payload); setForm({ ...form, email:'', full_name:'' }); load(); } catch(e:any){ setErr(e.message); } };
  const toggle = async (u:any) => { try { await api.patch(`/users/${u.id}`, { is_active: !u.is_active }); load(); } catch(e:any){ setErr(e.message); } };
  return (
    <div>
      <PageHeader title="User Management" subtitle="Manage system users and role assignments." />
      {err && <div className="mb-4 p-3 bg-red-50 text-red-700 rounded-lg text-sm">{err}</div>}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="card p-5">
          <h3 className="font-semibold text-navy-900 mb-4">Create User</h3>
          {!canManage ? <div className="text-sm text-slate-500">No permission.</div> :
          <form onSubmit={submit} className="space-y-3">
            <div><label className="label">Full Name</label><input className="input" value={form.full_name} onChange={e=>setForm({...form,full_name:e.target.value})} required /></div>
            <div><label className="label">Email</label><input className="input" type="email" value={form.email} onChange={e=>setForm({...form,email:e.target.value})} required /></div>
            <div><label className="label">Temporary Password</label><input className="input" value={form.password} onChange={e=>setForm({...form,password:e.target.value})} required /></div>
            <div><label className="label">Role</label><select className="input" value={form.role} onChange={e=>setForm({...form,role:e.target.value})}>
              {['Hospital Admin','Doctor','Nurse','Medical Records Officer','Patient', ...(user?.role==='Super Admin'?['Super Admin']:[])].map(r=><option key={r} value={r}>{r}</option>)}
            </select></div>
            <div><label className="label">Organization</label><select className="input" value={form.organization_id as any} onChange={e=>setForm({...form,organization_id:e.target.value})}>
              <option value="">None</option>
              {orgs.map((o:any)=><option key={o.id} value={o.id}>{o.name}</option>)}
            </select></div>
            <button className="btn-primary" type="submit">Create User</button>
          </form>}
        </div>
        <div className="card p-5 xl:col-span-2">
          <h3 className="font-semibold text-navy-900 mb-4">Users</h3>
          <div className="table-wrap"><table><thead><tr><th>Name</th><th>Email</th><th>Role</th><th>Organization</th><th>Status</th><th></th></tr></thead><tbody>
            {users.length===0 ? <tr><td colSpan={6}><Empty text="No users." /></td></tr> : users.map((u:any)=>(
              <tr key={u.id}><td className="font-medium">{u.full_name}</td><td>{u.email}</td><td>{u.role}</td><td>{u.organization_name || '-'}</td><td><span className={`badge ${u.is_active?'bg-green-100 text-green-700':'bg-slate-200 text-slate-700'}`}>{u.is_active?'Active':'Inactive'}</span></td><td>{canManage && <button className="text-xs text-teal-700 font-medium" onClick={()=>toggle(u)}>{u.is_active?'Deactivate':'Activate'}</button>}</td></tr>
            ))}
          </tbody></table></div>
        </div>
      </div>
    </div>
  );
}
