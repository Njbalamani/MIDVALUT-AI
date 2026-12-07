import React from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import {
  LayoutDashboard, Users, FileText, Brain, Share2, Building2, ArrowLeftRight,
  ShieldCheck, ScrollText, UserCog, Settings, LogOut, Stethoscope, Menu, Bell
} from 'lucide-react';

const nav = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/patients', label: 'Patients', icon: Users },
  { to: '/records', label: 'Medical Records', icon: FileText },
  { to: '/documents', label: 'Document Intelligence', icon: Brain },
  { to: '/fhir', label: 'FHIR Interoperability', icon: Share2 },
  { to: '/organizations', label: 'Organizations', icon: Building2 },
  { to: '/exchanges', label: 'Record Exchange', icon: ArrowLeftRight },
  { to: '/consents', label: 'Consent Management', icon: ShieldCheck },
  { to: '/audit', label: 'Audit Logs', icon: ScrollText },
  { to: '/reports', label: 'Reports', icon: FileText },
  { to: '/notifications', label: 'Notifications', icon: Bell },
  { to: '/users', label: 'User Management', icon: UserCog },
  { to: '/settings', label: 'System Settings', icon: Settings },
];

export default function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [open, setOpen] = React.useState(false);

  const handleLogout = async () => { await logout(); navigate('/login'); };

  return (
    <div className="min-h-screen bg-slate-50 flex">
      <aside className={`fixed inset-y-0 left-0 z-30 w-72 bg-navy-950 text-white transform transition-transform lg:translate-x-0 lg:static ${open ? 'translate-x-0' : '-translate-x-full'}`}>
        <div className="px-6 py-5 border-b border-white/10 flex items-center gap-3">
          <div className="h-10 w-10 rounded-lg bg-teal-500/20 flex items-center justify-center text-teal-300">
            <Stethoscope size={22} />
          </div>
          <div>
            <div className="font-extrabold text-lg tracking-tight">MedVault AI</div>
            <div className="text-xs text-slate-300">Healthcare Interoperability</div>
          </div>
        </div>
        <nav className="p-3 space-y-1 overflow-y-auto h-[calc(100vh-160px)]">
          {nav.map(item => {
            const Icon = item.icon;
            return (
              <NavLink key={item.to} to={item.to} end={item.to === '/'} onClick={() => setOpen(false)}
                className={({ isActive }) => `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition ${isActive ? 'bg-white/10 text-white' : 'text-slate-300 hover:bg-white/5 hover:text-white'}`}>
                <Icon size={18} />
                {item.label}
              </NavLink>
            );
          })}
        </nav>
        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-white/10 bg-navy-950">
          <div className="text-sm font-medium truncate">{user?.full_name}</div>
          <div className="text-xs text-slate-400 truncate">{user?.role} {user?.organization_name ? `· ${user.organization_name}` : ''}</div>
        </div>
      </aside>

      {open && <div className="fixed inset-0 bg-black/30 z-20 lg:hidden" onClick={() => setOpen(false)} />}

      <div className="flex-1 min-w-0">
        <header className="sticky top-0 z-10 bg-white/90 backdrop-blur border-b border-slate-200 px-4 sm:px-6 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <button className="lg:hidden p-2 rounded-md hover:bg-slate-100" onClick={() => setOpen(true)}><Menu size={20} /></button>
            <div>
              <div className="text-sm text-slate-500">Secure clinical workspace</div>
              <div className="text-sm font-semibold text-navy-900">{user?.organization_name || 'All Organizations'}</div>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <div className="hidden sm:block text-right">
              <div className="text-sm font-medium text-slate-800">{user?.email}</div>
              <div className="text-xs text-slate-500">{user?.role}</div>
            </div>
            <button onClick={handleLogout} className="btn-secondary"><LogOut size={16} /> <span className="hidden sm:inline">Sign out</span></button>
          </div>
        </header>
        <main className="p-4 sm:p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

