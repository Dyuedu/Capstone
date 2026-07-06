import { Route, Routes } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import AccountManagement from './pages/AccountManagement'
import AccountDetail from './pages/AccountDetail'
import RoleAndPermission from './pages/RoleAndPermission'
import RoleDetail from './pages/RoleDetail'
import AuditLogs from './pages/AuditLogs'
import SystemPolicies from './pages/SystemPolicies'
import DataRetentionPolicies from './pages/DataRetentionPolicies'
import ErasureRequests from './pages/ErasureRequests'
import NotificationPolicies from './pages/NotificationPolicies'

export default function AdminRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Dashboard />} />
      <Route path="accounts" element={<AccountManagement />} />
      <Route path="accounts/:id" element={<AccountDetail />} />
      <Route path="roles" element={<RoleAndPermission />} />
      <Route path="roles/:id" element={<RoleDetail />} />
      <Route path="audit-logs" element={<AuditLogs />} />
      <Route path="policies/system" element={<SystemPolicies />} />
      <Route path="policies/retention" element={<DataRetentionPolicies />} />
      <Route path="erasure-requests" element={<ErasureRequests />} />
      <Route path="policies/notifications" element={<NotificationPolicies />} />
    </Routes>
  )
}
