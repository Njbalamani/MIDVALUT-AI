import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import './index.css'
import { AuthProvider } from './context/AuthContext'
import { Protected } from './components/Protected'
import Layout from './components/Layout'
import LoginPage from './pages/LoginPage'
import DashboardPage from './pages/DashboardPage'
import PatientsPage from './pages/PatientsPage'
import PatientProfilePage from './pages/PatientProfilePage'
import RecordsPage from './pages/RecordsPage'
import DocumentsPage from './pages/DocumentsPage'
import FhirPage from './pages/FhirPage'
import OrganizationsPage from './pages/OrganizationsPage'
import ExchangesPage from './pages/ExchangesPage'
import ConsentsPage from './pages/ConsentsPage'
import AuditPage from './pages/AuditPage'
import UsersPage from './pages/UsersPage'
import SettingsPage from './pages/SettingsPage'
import NotificationsPage from './pages/NotificationsPage'
import ReportsPage from './pages/ReportsPage'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/" element={<Protected><Layout /></Protected>}>
            <Route index element={<DashboardPage />} />
            <Route path="patients" element={<PatientsPage />} />
            <Route path="patients/:id" element={<PatientProfilePage />} />
            <Route path="records" element={<RecordsPage />} />
            <Route path="documents" element={<DocumentsPage />} />
            <Route path="fhir" element={<FhirPage />} />
            <Route path="organizations" element={<OrganizationsPage />} />
            <Route path="exchanges" element={<ExchangesPage />} />
            <Route path="consents" element={<ConsentsPage />} />
            <Route path="audit" element={<AuditPage />} />
            <Route path="reports" element={<ReportsPage />} />
            <Route path="notifications" element={<NotificationsPage />} />
            <Route path="users" element={<UsersPage />} />
            <Route path="settings" element={<SettingsPage />} />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  </React.StrictMode>,
)

