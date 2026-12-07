import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { api } from '../api/client';
import { PageHeader, Badge, Empty } from '../components/ui';

export default function PatientProfilePage() {
  const { id } = useParams();
  const [patient, setPatient] = useState<any>(null);
  const [tab, setTab] = useState('overview');
  const [data, setData] = useState<any>({ encounters:[], records:[], conditions:[], allergies:[], observations:[], medications:[], reports:[], documents:[], timeline:[], consents:[] });
  const [err, setErr] = useState('');

  useEffect(() => { api.get(`/patients/${id}`).then(setPatient).catch(e=>setErr(e.message)); }, [id]);
  useEffect(() => {
    if (!id) return;
    const load = async () => {
      try {
        const [encounters, records, conditions, allergies, observations, medications, reports, documents, timeline, consents] = await Promise.all([
          api.get(`/patients/${id}/encounters`), api.get(`/patients/${id}/records`), api.get(`/patients/${id}/conditions`),
          api.get(`/patients/${id}/allergies`), api.get(`/patients/${id}/observations`), api.get(`/patients/${id}/medications`),
          api.get(`/patients/${id}/diagnostic-reports`), api.get(`/patients/${id}/documents`), api.get(`/patients/${id}/timeline`),
          api.get(`/consents?patient_id=${id}`)
        ]);
        setData({ encounters, records, conditions, allergies, observations, medications, reports, documents, timeline, consents });
      } catch (e: any) { setErr(e.message); }
    };
    load();
  }, [id]);

  if (err) return <div className="p-4 bg-red-50 text-red-700 rounded-lg">{err}</div>;
  if (!patient) return <div className="text-slate-500">Loading patient...</div>;

  const tabs = ['overview','encounters','records','conditions','medications','observations','reports','documents','timeline','consents'];
  return (
    <div>
      <PageHeader title={`${patient.first_name} ${patient.last_name}`} subtitle={`MRN: ${patient.mrn} · DOB: ${patient.dob} · ${patient.gender || ''}`} />
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-4 mb-6">
        <div className="card p-5 lg:col-span-1">
          <h3 className="font-semibold text-navy-900 mb-3">Patient Details</h3>
          <dl className="space-y-2 text-sm">
            {[['Blood Type', patient.blood_type],['Phone', patient.phone],['Email', patient.email],['Address', patient.address],['Emergency Contact', patient.emergency_contact_name],['Emergency Phone', patient.emergency_contact_phone],['FHIR ID', patient.fhir_id]].map(([k,v])=> (
              <div key={k as string}><dt className="text-slate-500">{k}</dt><dd className="text-slate-800 font-medium break-words">{(v as any) || '-'}</dd></div>
            ))}
          </dl>
        </div>
        <div className="card p-5 lg:col-span-3">
          <div className="flex flex-wrap gap-2 mb-4 border-b border-slate-200 pb-3">
            {tabs.map(t => <button key={t} onClick={()=>setTab(t)} className={`px-3 py-1.5 rounded-lg text-sm font-medium capitalize ${tab===t?'bg-navy-900 text-white':'text-slate-600 hover:bg-slate-100'}`}>{t}</button>)}
          </div>

          {tab === 'overview' && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div><h4 className="font-semibold mb-2">Active Conditions</h4>{data.conditions.length===0?<Empty text="No conditions."/>:<ul className="space-y-2">{data.conditions.map((c:any)=><li key={c.id} className="p-3 bg-slate-50 rounded-lg text-sm"><div className="font-medium">{c.name}</div><div className="text-slate-500">{c.code || ''} · {c.clinical_status}</div></li>)}</ul>}</div>
              <div><h4 className="font-semibold mb-2">Allergies</h4>{data.allergies.length===0?<Empty text="No allergies."/>:<ul className="space-y-2">{data.allergies.map((a:any)=><li key={a.id} className="p-3 bg-slate-50 rounded-lg text-sm"><div className="font-medium">{a.substance}</div><div className="text-slate-500">{a.reaction || ''} {a.severity?`· ${a.severity}`:''}</div></li>)}</ul>}</div>
              <div><h4 className="font-semibold mb-2">Medications</h4>{data.medications.length===0?<Empty text="No medications."/>:<ul className="space-y-2">{data.medications.map((m:any)=><li key={m.id} className="p-3 bg-slate-50 rounded-lg text-sm"><div className="font-medium">{m.name}</div><div className="text-slate-500">{m.dosage || ''} · {m.status}</div></li>)}</ul>}</div>
              <div><h4 className="font-semibold mb-2">Recent Observations</h4>{data.observations.length===0?<Empty text="No observations."/>:<ul className="space-y-2">{data.observations.slice(0,5).map((o:any)=><li key={o.id} className="p-3 bg-slate-50 rounded-lg text-sm flex justify-between"><span>{o.display}</span><span className="font-medium">{o.value} {o.unit}</span></li>)}</ul>}</div>
            </div>
          )}

          {tab === 'encounters' && (<div className="table-wrap"><table><thead><tr><th>Date</th><th>Type</th><th>Status</th><th>Reason</th></tr></thead><tbody>
            {data.encounters.length===0?<tr><td colSpan={4}><Empty text="No encounters."/></td></tr>:data.encounters.map((e:any)=><tr key={e.id}><td>{e.start_time?new Date(e.start_time).toLocaleString():'-'}</td><td className="capitalize">{e.encounter_type}</td><td><Badge status={e.status}/></td><td>{e.reason||'-'}</td></tr>)}
          </tbody></table></div>)}

          {tab === 'records' && (<div className="space-y-3">{data.records.length===0?<Empty text="No medical records."/>:data.records.map((r:any)=><div key={r.id} className="p-4 border border-slate-200 rounded-lg"><div className="flex justify-between gap-4"><div><div className="font-semibold text-navy-900">{r.title}</div><div className="text-xs text-slate-500 mt-1">{r.record_type} · {r.created_at?new Date(r.created_at).toLocaleString():''}</div></div><Badge status={r.record_type}/></div><p className="text-sm text-slate-700 mt-2 whitespace-pre-wrap">{r.content||'-'}</p></div>)}</div>)}

          {tab === 'conditions' && (<div className="table-wrap"><table><thead><tr><th>Condition</th><th>Code</th><th>Status</th><th>Notes</th></tr></thead><tbody>{data.conditions.length===0?<tr><td colSpan={4}><Empty text="No conditions."/></td></tr>:data.conditions.map((c:any)=><tr key={c.id}><td className="font-medium">{c.name}</td><td>{c.code||'-'}</td><td><Badge status={c.clinical_status}/></td><td>{c.notes||'-'}</td></tr>)}</tbody></table></div>)}

          {tab === 'medications' && (<div className="table-wrap"><table><thead><tr><th>Medication</th><th>Dosage</th><th>Status</th><th>Prescribed By</th></tr></thead><tbody>{data.medications.length===0?<tr><td colSpan={4}><Empty text="No medications."/></td></tr>:data.medications.map((m:any)=><tr key={m.id}><td className="font-medium">{m.name}</td><td>{m.dosage||'-'}</td><td><Badge status={m.status}/></td><td>{m.prescribed_by||'-'}</td></tr>)}</tbody></table></div>)}

          {tab === 'observations' && (<div className="table-wrap"><table><thead><tr><th>Date</th><th>Observation</th><th>Value</th><th>Code</th></tr></thead><tbody>{data.observations.length===0?<tr><td colSpan={4}><Empty text="No observations."/></td></tr>:data.observations.map((o:any)=><tr key={o.id}><td>{o.effective_at?new Date(o.effective_at).toLocaleString():'-'}</td><td>{o.display}</td><td className="font-medium">{o.value} {o.unit}</td><td>{o.code||'-'}</td></tr>)}</tbody></table></div>)}

          {tab === 'reports' && (<div className="space-y-3">{data.reports.length===0?<Empty text="No diagnostic reports."/>:data.reports.map((r:any)=><div key={r.id} className="p-4 border border-slate-200 rounded-lg"><div className="flex justify-between"><div className="font-semibold">{r.title}</div><Badge status={r.status}/></div><div className="text-xs text-slate-500 mt-1">{r.issued_at?new Date(r.issued_at).toLocaleString():''}</div><p className="text-sm mt-2">{r.conclusion||'-'}</p></div>)}</div>)}

          {tab === 'documents' && (<div className="space-y-3">{data.documents.length===0?<Empty text="No documents."/>:data.documents.map((d:any)=><div key={d.id} className="p-4 border border-slate-200 rounded-lg"><div className="flex items-center justify-between gap-4"><div><div className="font-semibold">{d.original_filename}</div><div className="text-xs text-slate-500">{d.doc_type} · {(d.file_size/1024).toFixed(1)} KB · {d.created_at?new Date(d.created_at).toLocaleString():''}</div></div><Badge status={d.status}/></div>{d.summary && <p className="text-sm text-slate-700 mt-2"><span className="font-medium text-slate-600">AI Summary:</span> {d.summary}</p>}</div>)}</div>)}

          {tab === 'timeline' && (<div className="space-y-3">{data.timeline.length===0?<Empty text="No timeline events."/>:data.timeline.map((t:any,i:number)=><div key={i} className="flex gap-3"><div className="mt-1 h-2.5 w-2.5 rounded-full bg-teal-600 flex-shrink-0" /><div className="pb-3 border-b border-slate-100 flex-1"><div className="flex justify-between gap-4"><div className="font-medium text-slate-800">{t.title}</div><div className="text-xs text-slate-400">{t.date?new Date(t.date).toLocaleString():''}</div></div><div className="text-sm text-slate-500 capitalize">{t.type.replace('_',' ')} {t.detail?`· ${t.detail}`:''}</div></div></div>)}</div>)}

          {tab === 'consents' && (<div className="table-wrap"><table><thead><tr><th>Granted To Org</th><th>Scope</th><th>Status</th><th>Purpose</th><th>Granted</th></tr></thead><tbody>{data.consents.length===0?<tr><td colSpan={5}><Empty text="No consents."/></td></tr>:data.consents.map((c:any)=><tr key={c.id}><td>Org #{c.granted_to_org_id}</td><td>{c.scope}</td><td><Badge status={c.status}/></td><td>{c.purpose||'-'}</td><td>{c.granted_at?new Date(c.granted_at).toLocaleString():''}</td></tr>)}</tbody></table></div>)}
        </div>
      </div>
    </div>
  );
}
