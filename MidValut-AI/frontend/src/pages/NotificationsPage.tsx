import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { PageHeader, Empty } from '../components/ui';

export default function NotificationsPage() {
  const [items, setItems] = useState<any[]>([]);
  const [err, setErr] = useState('');
  const load = ()=> api.get('/notifications').then(setItems).catch(e=>setErr(e.message));
  useEffect(()=>{ load(); },[]);
  const markAll = async ()=>{ await api.post('/notifications/read-all',{}); load(); };
  const markOne = async (id:number)=>{ await api.post(`/notifications/${id}/read`,{}); load(); };
  return (
    <div>
      <PageHeader title="Notifications" subtitle="In-app alerts for document processing, exchange requests, and system events." action={<button className="btn-secondary" onClick={markAll}>Mark all read</button>} />
      {err && <div className="mb-4 p-3 bg-red-50 text-red-700 rounded-lg text-sm">{err}</div>}
      <div className="card p-5">
        <div className="space-y-3">
          {items.length===0 ? <Empty text="No notifications." /> : items.map((n:any)=>(
            <div key={n.id} className={`p-4 rounded-lg border ${n.is_read?'bg-white border-slate-200':'bg-teal-50 border-teal-100'}`}>
              <div className="flex items-start justify-between gap-4">
                <div>
                  <div className="font-semibold text-navy-900">{n.title}</div>
                  <div className="text-sm text-slate-700 mt-1">{n.message}</div>
                  <div className="text-xs text-slate-500 mt-2">{n.created_at ? new Date(n.created_at).toLocaleString():''} · {n.type}</div>
                </div>
                {!n.is_read && <button className="text-xs text-teal-700 font-medium" onClick={()=>markOne(n.id)}>Mark read</button>}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
