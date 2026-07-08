export type ScreenEntry = { id: string; label: string; path: string }

export const adminScreens: ScreenEntry[] = [
  { id: 'ADM-01', label: 'System Dashboard', path: '/admin' },
  { id: 'ADM-02', label: 'Account Management', path: '/admin/accounts' },
  { id: 'ADM-03', label: 'Account Detail', path: '/admin/accounts/ACC-001' },
  { id: 'ADM-04', label: 'Role & Permission', path: '/admin/roles' },
  { id: 'ADM-05', label: 'Role Detail', path: '/admin/roles/SALES_STAFF' },
  { id: 'ADM-06', label: 'Audit Logs', path: '/admin/audit-logs' },
  { id: 'ADM-07', label: 'System Policies', path: '/admin/policies/system' },
  { id: 'ADM-08', label: 'Data Retention Policies', path: '/admin/policies/retention' },
  { id: 'ADM-09', label: 'Erasure Requests', path: '/admin/erasure-requests' },
  { id: 'ADM-10', label: 'Notification Policies', path: '/admin/policies/notifications' },
]
