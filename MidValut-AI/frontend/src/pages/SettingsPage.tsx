import React, { useState } from 'react';
import { PageHeader } from '../components/ui';
import { useAuth } from '../context/AuthContext';
import { api } from '../api/client';

export default function SettingsPage() {
  const { user } = useAuth();
  const [pw, setPw] = useState({ current_password: '', new_password: '' });
  const [msg, setMsg] = useState('');
  const [err, setErr] = useState('');
  const changePw = async (e: React.FormEvent) => {
    e.preventDefault(); setMsg(''); setErr('');
    try { await api.post('/auth/change-password', pw); setMsg('Password updated.'); setPw({ current_password:'', new_password:'' }); }
    catch(e:any){ setErr(e.message); }
  };
  return (
    <div>
      <PageHeader title="System Settings" subtitle="Environment and security configuration overview." />
      {msg && <div className="mb-4 p-3 bg-green-50 text-green-700 rounded-lg text-sm">{msg}</div>}
      {err && <div className="mb-4 p-3 bg-red-50 text-red-700 rounded-lg text-sm">{err}</div>}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card p-5">
          <h3 className="font-semibold text-navy-900 mb-4">Session & Identity</h3>
          <dl className="space-y-3 text-sm">
            <div className="flex justify-between"><dt className="text-slate-500">Signed in as</dt><dd className="font-medium">{user?.full_name}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-500">Role</dt><dd className="font-medium">{user?.role}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-500">Organization</dt><dd className="font-medium">{user?.organization_name || 'N/A'}</dd></div>
            <div className="flex justify-between"><dt className="text-slate-500">MFA</dt><dd className="font-medium">{user?.mfa_enabled ? 'Enabled' : 'Not enabled (configurable)'}</dd></div>
          </dl>
        </div>
        <div className="card p-5">
          <h3 className="font-semibold text-navy-900 mb-4">Change Password</h3>
          <form onSubmit={changePw} className="space-y-3">
            <div><label className="label">Current Password</label><input className="input" type="password" value={pw.current_password} onChange={e=>setPw({...pw,current_password:e.target.value})} required /></div>
            <div><label className="label">New Password</label><input className="input" type="password" value={pw.new_password} onChange={e=>setPw({...pw,new_password:e.target.value})} required minLength={8} /></div>
            <button className="btn-primary" type="submit">Update Password</button>
          </form>
        </div>
        <div className="card p-5 lg:col-span-2">
          <h3 className="font-semibold text-navy-900 mb-4">Platform Configuration</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm text-slate-700">
            <p><span className="font-medium">Authentication:</span> JWT access + refresh tokens, bcrypt password hashing, account lockout after repeated failures.</p>
            <p><span className="font-medium">API Security:</span> Role-based access control, organization/consent checks, rate limiting, CORS configuration, input validation.</p>
            <p><span className="font-medium">Interoperability:</span> FHIR R4 resource export/import/validation for supported clinical resources.</p>
            <p><span className="font-medium">Document AI:</span> Configurable local extraction pipeline with safe fallback; plug in OCR/LLM services via environment variables.</p>
            <p><span className="font-medium">Notifications:</span> In-app alerts for document processing and exchange requests.</p>
            <p><span className="font-medium">Data policy:</span> Development/demo uses synthetic records only. Configure secrets in <code>.env</code> (see <code>.env.example</code>).</p>
          </div>
        </div>
      </div>
    </div>
  );
}
