import React from 'react';

export function PageHeader({ title, subtitle, action }: { title: string; subtitle?: string; action?: React.ReactNode }) {
  return (
    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
      <div>
        <h1 className="text-2xl font-bold text-navy-900">{title}</h1>
        {subtitle && <p className="text-slate-500 mt-1">{subtitle}</p>}
      </div>
      {action}
    </div>
  );
}

export function StatCard({ label, value, icon: Icon, tone = 'teal' }: { label: string; value: any; icon: any; tone?: string }) {
  const tones: any = { teal: 'bg-teal-50 text-teal-700', navy: 'bg-blue-50 text-navy-900', amber: 'bg-amber-50 text-amber-700', rose: 'bg-rose-50 text-rose-700' };
  return (
    <div className="card p-5">
      <div className="flex items-start justify-between">
        <div>
          <div className="text-sm text-slate-500 font-medium">{label}</div>
          <div className="text-3xl font-extrabold text-navy-900 mt-2">{value ?? '-'}</div>
        </div>
        <div className={`h-10 w-10 rounded-lg flex items-center justify-center ${tones[tone] || tones.teal}`}><Icon size={20} /></div>
      </div>
    </div>
  );
}

export function Empty({ text }: { text: string }) {
  return <div className="py-10 text-center text-slate-500 text-sm">{text}</div>;
}

export function Badge({ status }: { status: string }) {
  const s = (status || '').toLowerCase();
  const map: any = {
    active: 'bg-green-100 text-green-700', completed: 'bg-green-100 text-green-700', processed: 'bg-green-100 text-green-700', approved: 'bg-green-100 text-green-700', final: 'bg-green-100 text-green-700',
    pending: 'bg-amber-100 text-amber-700', processing: 'bg-amber-100 text-amber-700', uploaded: 'bg-blue-100 text-blue-700',
    failed: 'bg-red-100 text-red-700', rejected: 'bg-red-100 text-red-700', revoked: 'bg-red-100 text-red-700', expired: 'bg-slate-200 text-slate-700',
  };
  return <span className={`badge ${map[s] || 'bg-slate-100 text-slate-700'}`}>{status}</span>;
}
