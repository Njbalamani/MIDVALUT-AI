import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { PageHeader, Empty } from '../components/ui';

export default function AuditPage() {
  const [logs, setLogs] = useState<any[]>([]);
  const [events, setEvents] = useState<any[]>([]);
  const [action, setAction] = useState('');
  const [err, setErr] = useState('');
  const load = () => {
    const qs = action ? `?action=${encodeURIComponent(action)}` : '';
    api.get(`/audit-logs${qs}`).then(setLogs).catch(e=>setErr(e.message));
    api.get('/security-events').then(setEvents).catch(()=>{});
  };
  useEffect(()=>{ load(); },[]);
  return (
    <div>
      <PageHeader title="Audit Logs" subtitle="Immutable record of sensitive access, changes, and security events." action={<button className="btn-secondary" onClick={load}>Refresh</button>} />
      {err && <div className="mb-4 p-3 bg-red-50 text-red-700 rounded-lg text-sm">{err}</div>}
      <div className="card p-5 mb-6">
        <div className="flex gap-2 items-end">
          <div className="flex-1 max-w-sm"><label className="label">Filter by action</label><input className="input" placeholder="e.g. patient.view" value={action} onChange={e=>setAction(e.target.value)} /></div>
          <button className="btn-primary" onClick={load}>Apply</button>
        </div>
      </div>
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="card p-5 xl:col-span-2">
          <h3 className="font-semibold text-navy-900 mb-4">Audit Trail</h3>
          <div className="table-wrap"><table><thead><tr><th>Time</th><th>User</th><th>Action</th><th>Resource</th><th>Patient</th><th>IP</th></tr></thead><tbody>
            {logs.length===0 ? <tr><td colSpan={6}><Empty text="No audit logs." /></td></tr> : logs.map((l:any)=>(
              <tr key={l.id}><td className="text-xs text-slate-500 whitespace-nowrap">{l.timestamp?new Date(l.timestamp).toLocaleString():''}</td><td>{l.user_id ?? '-'}</td><td className="font-medium text-slate-800">{l.action}</td><td className="text-xs text-slate-500">{l.resource_type||'-'} {l.resource_id?`#${l.resource_id}`:''}</td><td>{l.patient_id ?? '-'}</td><td className="text-xs text-slate-500">{l.ip_address||'-'}</td></tr>
            ))}
          </tbody></table></div>
        </div>
        <div className="card p-5">
          <h3 className="font-semibold text-navy-900 mb-4">Security Events</h3>
          <div className="space-y-3">
            {events.length===0 ? <Empty text="No security events." /> : events.map((e:any)=>(
              <div key={e.id} className="p-3 bg-slate-50 rounded-lg border border-slate-100">
                <div className="text-sm font-medium text-slate-800 capitalize">{(e.event_type||'').replace(/_/g,' ')}</div>
                <div className="text-xs text-slate-500">{e.email || 'system'} · {e.ip_address || '-'}</div>
                <div className="text-xs text-slate-400 mt-1">{e.timestamp?new Date(e.timestamp).toLocaleString():''}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
