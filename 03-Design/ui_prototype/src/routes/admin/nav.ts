import {
  Bell,
  FileClock,
  LayoutDashboard,
  ScrollText,
  Settings,
  ShieldCheck,
  Trash2,
  Users,
} from 'lucide-react'
import type { NavItem } from '../../shared/types'

export const navGroups: { title?: string; items: NavItem[] }[] = [
  {
    items: [{ id: 'ADM-01', label: 'Dashboard', path: '/admin', icon: LayoutDashboard }],
  },
  {
    title: 'Người dùng',
    items: [
      { id: 'ADM-02', label: 'Account Management', path: '/admin/accounts', icon: Users },
      { id: 'ADM-04', label: 'Role & Permission', path: '/admin/roles', icon: ShieldCheck },
    ],
  },
  {
    title: 'Giám sát',
    items: [
      { id: 'ADM-06', label: 'Audit Logs', path: '/admin/audit-logs', icon: ScrollText },
      { id: 'ADM-09', label: 'Erasure Requests', path: '/admin/erasure-requests', icon: Trash2 },
    ],
  },
  {
    title: 'Cấu hình hệ thống',
    items: [
      { id: 'ADM-07', label: 'System Policies', path: '/admin/policies/system', icon: Settings },
      { id: 'ADM-08', label: 'Data Retention Policies', path: '/admin/policies/retention', icon: FileClock },
      { id: 'ADM-10', label: 'Notification Policies', path: '/admin/policies/notifications', icon: Bell },
    ],
  },
]
