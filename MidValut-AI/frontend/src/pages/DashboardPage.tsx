import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { PageHeader, StatCard } from '../components/ui';
import { Users, Building2, FileText, Files, ArrowLeftRight, Brain, Activity, ShieldAlert } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, PieChart, Pie, Cell } from 'recharts';

const COLORS = ['#0f766e', '#14a3a1', '#163a66', '#f59e0b', '#ef4444'];

export default function DashboardPage() {
  const [stats, setStats] = useState<any>(null);
  const [err, setErr] = useState('');
  useEffect(() => { api.get('/dashboard/stats').then(setStats).catch(e => setErr(e.message)); }, []);
  if (err) return <div className="text-red-600">{err}</div>;
  if (!stats) return <div className="text-slate-500">Loading dashboard...</div>;
  const monthNames = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  const monthly = (stats.monthly_records || []).map((m: any) => ({ name: monthNames[m.month-1], records: m.count }));
  const pie = (stats.document_processing_stats || []).filter((x: any) => x.count > 0);

  return (
    <div>
      <PageHeader title="Dashboard" subtitle="Operational overview of records, interoperability, and security activity." />
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4 mb-6">
        <StatCard label="Registered Patients" value={stats.total_patients} icon={Users} tone="teal" />
        <StatCard label="Healthcare Organizations" value={stats.total_organizations} icon={Building2} tone="navy" />
        <StatCard label="Medical Records" value={stats.total_records} icon={FileText} tone="teal" />
        <StatCard label="Documents Uploaded" value={stats.total_documents} icon={Files} tone="navy" />
        <StatCard label="Documents Processed (AI)" value={stats.processed_documents} icon={Brain} tone="teal" />
        <StatCard label="Pending Exchanges" value={stats.pending_exchanges} icon={ArrowLeftRight} tone="amber" />
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6 mb-6">
        <div className="card p-5 xl:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <div><h3 className="font-semibold text-navy-900">Records by Month</h3><p className="text-sm text-slate-500">Record creation volume (current dataset)</p></div>
            <Activity size={18} className="text-slate-400" />
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={monthly}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                <XAxis dataKey="name" tick={{fontSize:12}} />
                <YAxis tick={{fontSize:12}} allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="records" fill="#0f766e" radius={[4,4,0,0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="card p-5">
          <h3 className="font-semibold text-navy-900 mb-1">Document Processing</h3>
          <p className="text-sm text-slate-500 mb-4">AI pipeline status distribution</p>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={pie.length ? pie : [{status:'none', count:1}]} dataKey="count" nameKey="status" innerRadius={55} outerRadius={80} paddingAngle={3}>
                  {(pie.length ? pie : [{status:'none',count:1}]).map((_: any, i: number) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="space-y-2 mt-2">
            {(stats.document_processing_stats || []).map((s: any, i: number) => (
              <div key={s.status} className="flex items-center justify-between text-sm">
                <div className="flex items-center gap-2"><span className="h-2.5 w-2.5 rounded-full" style={{background: COLORS[i % COLORS.length]}} /> <span className="capitalize text-slate-600">{s.status}</span></div>
                <span className="font-semibold text-slate-800">{s.count}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="card p-5">
          <h3 className="font-semibold text-navy-900 mb-4">Recent Activity</h3>
          <div className="space-y-3">
            {(stats.recent_activity || []).length === 0 && <div className="text-sm text-slate-500">No activity yet.</div>}
            {(stats.recent_activity || []).map((a: any, i: number) => (
              <div key={i} className="flex items-start justify-between gap-4 py-2 border-b border-slate-100 last:border-0">
                <div>
                  <div className="text-sm font-medium text-slate-800">{a.action}</div>
                  <div className="text-xs text-slate-500">{a.resource_type || 'system'} {a.user_id ? `· user #${a.user_id}` : ''}</div>
                </div>
                <div className="text-xs text-slate-400 whitespace-nowrap">{a.timestamp ? new Date(a.timestamp).toLocaleString() : ''}</div>
              </div>
            ))}
          </div>
        </div>
        <div className="card p-5">
          <div className="flex items-center gap-2 mb-4"><ShieldAlert size={18} className="text-amber-600" /><h3 className="font-semibold text-navy-900">Security & Access Events</h3></div>
          <div className="space-y-3">
            {(stats.security_events || []).length === 0 && <div className="text-sm text-slate-500">No security events.</div>}
            {(stats.security_events || []).map((e: any, i: number) => (
              <div key={i} className="flex items-start justify-between gap-4 py-2 border-b border-slate-100 last:border-0">
                <div>
                  <div className="text-sm font-medium text-slate-800 capitalize">{(e.event_type || '').replace(/_/g,' ')}</div>
                  <div className="text-xs text-slate-500">{e.email || 'system'}</div>
                </div>
                <div className="text-xs text-slate-400 whitespace-nowrap">{e.timestamp ? new Date(e.timestamp).toLocaleString() : ''}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
