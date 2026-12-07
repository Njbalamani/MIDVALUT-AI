import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Stethoscope, Shield, Lock } from 'lucide-react';

export default function LoginPage() {
  const { login } = useAuth();
  const nav = useNavigate();
  const [email, setEmail] = useState('admin@medvault.local');
  const [password, setPassword] = useState('Password123!');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(''); setLoading(true);
    try {
      await login(email, password);
      nav('/');
    } catch (err: any) {
      setError(err.message || 'Login failed');
    } finally { setLoading(false); }
  };

  return (
    <div className="min-h-screen bg-slate-100 flex">
      <div className="hidden lg:flex lg:w-1/2 bg-navy-950 text-white p-12 flex-col justify-between relative overflow-hidden">
        <div className="absolute inset-0 opacity-20" style={{backgroundImage:'radial-gradient(circle at 20% 20%, #14a3a1 0, transparent 35%), radial-gradient(circle at 80% 60%, #3b82f6 0, transparent 30%)'}} />
        <div className="relative">
          <div className="flex items-center gap-3 mb-10">
            <div className="h-12 w-12 rounded-xl bg-teal-500/20 flex items-center justify-center text-teal-300"><Stethoscope size={26} /></div>
            <div>
              <div className="text-2xl font-extrabold tracking-tight">MedVault AI</div>
              <div className="text-slate-300 text-sm">Healthcare Interoperability Platform</div>
            </div>
          </div>
          <h1 className="text-4xl font-extrabold leading-tight mb-4">Secure, connected, <span className="text-teal-300">intelligent</span> care records.</h1>
          <p className="text-slate-300 text-lg max-w-md">A centralized platform for interoperable medical records, consent-aware exchange, and AI-assisted document intelligence.</p>
        </div>
        <div className="relative grid grid-cols-2 gap-4">
          <div className="bg-white/5 border border-white/10 rounded-xl p-4">
            <Shield className="text-teal-300 mb-2" size={20} />
            <div className="font-semibold">Consent-aware access</div>
            <div className="text-sm text-slate-300">Role and organization controls with audit trails.</div>
          </div>
          <div className="bg-white/5 border border-white/10 rounded-xl p-4">
            <Lock className="text-teal-300 mb-2" size={20} />
            <div className="font-semibold">FHIR-ready exchange</div>
            <div className="text-sm text-slate-300">Structured clinical data for interoperability workflows.</div>
          </div>
        </div>
      </div>
      <div className="flex-1 flex items-center justify-center p-6">
        <div className="w-full max-w-md">
          <div className="lg:hidden flex items-center gap-3 mb-8">
            <div className="h-10 w-10 rounded-lg bg-navy-900 flex items-center justify-center text-teal-300"><Stethoscope size={22} /></div>
            <div className="text-xl font-extrabold text-navy-900">MedVault AI</div>
          </div>
          <div className="card p-8">
            <h2 className="text-2xl font-bold text-navy-900">Sign in</h2>
            <p className="text-slate-500 mt-1 mb-6">Access your secure clinical workspace.</p>
            {error && <div className="mb-4 p-3 rounded-lg bg-red-50 text-red-700 text-sm border border-red-100">{error}</div>}
            <form onSubmit={onSubmit} className="space-y-4">
              <div>
                <label className="label">Email</label>
                <input className="input" type="email" value={email} onChange={e => setEmail(e.target.value)} required />
              </div>
              <div>
                <label className="label">Password</label>
                <input className="input" type="password" value={password} onChange={e => setPassword(e.target.value)} required />
              </div>
              <button className="btn-primary w-full justify-center" disabled={loading}>{loading ? 'Signing in...' : 'Sign in securely'}</button>
            </form>
            <div className="mt-6 p-3 bg-slate-50 rounded-lg border border-slate-200">
              <div className="text-xs font-semibold text-slate-600 mb-1">Demo accounts (password: Password123!)</div>
              <div className="text-xs text-slate-500 space-y-0.5">
                <div>admin@medvault.local (Super Admin)</div>
                <div>dr.smith@generalhospital.example (Doctor)</div>
                <div>records@generalhospital.example (Records Officer)</div>
              </div>
            </div>
          </div>
          <p className="text-xs text-slate-500 mt-4 text-center">Authorized use only. All access is monitored and audited.</p>
        </div>
      </div>
    </div>
  );
}
