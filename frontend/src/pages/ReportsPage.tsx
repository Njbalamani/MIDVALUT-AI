import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { PageHeader } from '../components/ui';

export default function ReportsPage() {
  const [patients, setPatients] = useState<any[]>([]);
  const [selected, setSelected] = useState('');
  const [report, setReport] = useState<any>(null);
  const [err, setErr] = useState('');
  useEffect(()=>{ api.get('/patients').then(p=>{ setPatients(p); if(p[0]) setSelected(String(p[0].id)); }).catch(e=>setErr(e.message)); },[]);
  const generate = async ()=>{ setErr(''); try{ setReport(await api.get(`/reports/patient-summary/${selected}`)); } catch(e:any){ setErr(e.message); } };
  const exportAudit = async ()=>{
    const token = localStorage.getItem('mv_access');
    const res = await fetch('/api/v1/reports/audit-export', { headers: { Authorization: `Bearer ${token}` }});
    if(!res.ok){ setErr('Export failed (admin role required).'); return; }
    const blob = await res.blob(); const url = URL.createObjectURL(blob); const a = document.createElement('a');
    a.href=url; a.download='audit_logs.csv'; a.click(); URL.revokeObjectURL(url);
  };
  return (
    <div>
      <PageHeader title="Reports" subtitle="Generate patient summary reports and export audit logs." action={<button className="btn-secondary" onClick={exportAudit}>Export Audit CSV</button>} />
      {err && <div className="mb-4 p-3 bg-red-50 text-red-700 rounded-lg text-sm">{err}</div>}
      <div className="card p-5 mb-6">
        <div className="flex gap-3 items-end">
          <div className="flex-1"><label className="label">Patient</label><select className="input" value={selected} onChange={e=>setSelected(e.target.value)}>{patients.map((p:any)=><option key={p.id} value={p.id}>{p.mrn} - {p.first_name} {p.last_name}</option>)}</select></div>
          <button className="btn-primary" onClick={generate}>Generate Summary</button>
        </div>
      </div>
      {report && (
        <div className="card p-5">
          <div className="flex justify-between items-start gap-4 mb-4">
            <div>
              <h3 className="font-semibold text-navy-900 text-lg">Patient Summary Report</h3>
              <div className="text-sm text-slate-500">{report.patient.name} · MRN {report.patient.mrn} · DOB {report.patient.dob}</div>
            </div>
            <div className="text-xs text-slate-500">Generated {new Date(report.generated_at).toLocaleString()}</div>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-4">
            {Object.entries(report.counts).map(([k,v]:any)=>(<div key={k} className="bg-slate-50 rounded-lg p-3 border border-slate-100"><div className="text-xs text-slate-500 capitalize">{k.replace(/_/g,' ')}</div><div className="text-xl font-bold text-navy-900">{v}</div></div>))}
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div><h4 className="font-semibold mb-2">Conditions</h4><ul className="text-sm space-y-1">{report.conditions.length?report.conditions.map((c:any,i:number)=><li key={i}>{c.name} ({c.status})</li>):<li className="text-slate-500">None</li>}</ul></div>
            <div><h4 className="font-semibold mb-2">Medications</h4><ul className="text-sm space-y-1">{report.medications.length?report.medications.map((m:any,i:number)=><li key={i}>{m.name} - {m.dosage || 'n/a'} ({m.status})</li>):<li className="text-slate-500">None</li>}</ul></div>
          </div>
          <div className="mt-4"><h4 className="font-semibold mb-2">Recent Observations</h4><div className="table-wrap"><table><thead><tr><th>Observation</th><th>Value</th><th>Date</th></tr></thead><tbody>{report.recent_observations.length?report.recent_observations.map((o:any,i:number)=><tr key={i}><td>{o.display}</td><td>{o.value} {o.unit}</td><td className="text-xs text-slate-500">{o.date?new Date(o.date).toLocaleString():''}</td></tr>):<tr><td colSpan={3} className="text-slate-500 py-3">None</td></tr>}</tbody></table></div></div>
          <div className="mt-4 p-3 bg-amber-50 border border-amber-100 rounded text-xs text-amber-800">{report.disclaimer}</div>
        </div>
      )}
    </div>
  );
}
