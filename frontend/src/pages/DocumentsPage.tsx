import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { PageHeader, Badge, Empty } from '../components/ui';
import { Upload, FileText, Download } from 'lucide-react';

export default function DocumentsPage() {
  const [patients, setPatients] = useState<any[]>([]);
  const [selected, setSelected] = useState('');
  const [docs, setDocs] = useState<any[]>([]);
  const [file, setFile] = useState<File | null>(null);
  const [msg, setMsg] = useState('');
  const [err, setErr] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(()=>{ api.get('/patients').then(p=>{ setPatients(p); if(p[0]) setSelected(String(p[0].id)); }).catch(e=>setErr(e.message)); },[]);
  const loadDocs = (pid: string) => { if(!pid) return; api.get(`/patients/${pid}/documents`).then(setDocs).catch(e=>setErr(e.message)); };
  useEffect(()=>{ loadDocs(selected); },[selected]);

  const upload = async (e: React.FormEvent) => {
    e.preventDefault(); if(!file || !selected) return;
    setLoading(true); setErr(''); setMsg('');
    try {
      const fd = new FormData();
      fd.append('patient_id', selected);
      fd.append('file', file);
      const res = await api.post('/documents/upload', fd);
      setMsg(`Uploaded and processed (status: ${res.status}).`);
      setFile(null);
      (document.getElementById('doc-file') as HTMLInputElement).value = '';
      loadDocs(selected);
    } catch (e:any) { setErr(e.message); }
    finally { setLoading(false); }
  };

  const download = async (id: number, name: string) => {
    const { access } = await import('../api/client').then(m=>({access: m.getTokens().access}));
    const res = await fetch(`/api/v1/documents/${id}/download`, { headers: { Authorization: `Bearer ${access}` }});
    if(!res.ok){ setErr('Download failed'); return; }
    const blob = await res.blob(); const url = URL.createObjectURL(blob);
    const a = document.createElement('a'); a.href=url; a.download=name; a.click(); URL.revokeObjectURL(url);
  };

  return (
    <div>
      <PageHeader title="Document Intelligence" subtitle="Upload clinical documents, extract key information, and review AI-assisted summaries (not a diagnosis)." />
      {err && <div className="mb-4 p-3 bg-red-50 text-red-700 rounded-lg text-sm">{err}</div>}
      {msg && <div className="mb-4 p-3 bg-green-50 text-green-700 rounded-lg text-sm">{msg}</div>}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="card p-5">
          <h3 className="font-semibold text-navy-900 mb-4">Upload Document</h3>
          <form onSubmit={upload} className="space-y-4">
            <div>
              <label className="label">Patient</label>
              <select className="input" value={selected} onChange={e=>setSelected(e.target.value)}>
                {patients.map(p=><option key={p.id} value={p.id}>{p.mrn} - {p.first_name} {p.last_name}</option>)}
              </select>
            </div>
            <div>
              <label className="label">File (PDF, image, text)</label>
              <input id="doc-file" className="input" type="file" accept=".pdf,.png,.jpg,.jpeg,.tif,.tiff,.txt" onChange={e=>setFile(e.target.files?.[0] || null)} required />
              <p className="text-xs text-slate-500 mt-1">Max 10MB. Uploaded files are stored securely and preserved as source documents.</p>
            </div>
            <button className="btn-primary" disabled={loading || !file}><Upload size={16}/>{loading ? 'Processing...' : 'Upload & Process'}</button>
          </form>
          <div className="mt-6 p-3 bg-amber-50 border border-amber-100 rounded-lg text-xs text-amber-800">
            AI summaries are assistive only and may miss details. Always review the original source document before clinical decisions.
          </div>
        </div>
        <div className="card p-5 xl:col-span-2">
          <h3 className="font-semibold text-navy-900 mb-4">Processed Documents</h3>
          <div className="space-y-4">
            {docs.length===0 ? <Empty text="No documents for this patient." /> : docs.map((d:any)=>(
              <div key={d.id} className="border border-slate-200 rounded-lg p-4">
                <div className="flex items-start justify-between gap-4">
                  <div className="flex items-start gap-3">
                    <div className="h-10 w-10 rounded-lg bg-slate-100 flex items-center justify-center text-slate-600"><FileText size={18}/></div>
                    <div>
                      <div className="font-semibold text-navy-900">{d.original_filename}</div>
                      <div className="text-xs text-slate-500">{d.doc_type || 'Unclassified'} · {(d.file_size/1024).toFixed(1)} KB · {d.created_at ? new Date(d.created_at).toLocaleString() : ''}</div>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge status={d.status} />
                    <button className="btn-secondary py-1.5 px-2.5" onClick={()=>download(d.id, d.original_filename)}><Download size={14}/></button>
                  </div>
                </div>
                <div className="mt-3 grid grid-cols-1 md:grid-cols-2 gap-3">
                  <div className="bg-slate-50 rounded-lg p-3">
                    <div className="text-xs font-semibold text-slate-600 mb-1">AI Summary (source-linked)</div>
                    <p className="text-sm text-slate-700 whitespace-pre-wrap">{d.summary || 'No summary available.'}</p>
                  </div>
                  <div className="bg-slate-50 rounded-lg p-3">
                    <div className="text-xs font-semibold text-slate-600 mb-1">Extraction Details</div>
                    <div className="text-sm text-slate-700"><span className="text-slate-500">Classification:</span> {d.classification || '-'}</div>
                    <div className="text-sm text-slate-700"><span className="text-slate-500">Confidence:</span> {d.confidence || '-'}</div>
                    <div className="text-sm text-slate-700 mt-1"><span className="text-slate-500">Entities:</span> <span className="break-words">{d.extracted_entities || '-'}</span></div>
                    <div className="text-xs text-slate-500 mt-2">Source document ID: #{d.source_document_id}</div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
