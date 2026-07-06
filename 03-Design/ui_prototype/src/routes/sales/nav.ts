import { BarChart3, Bell, Inbox, LayoutDashboard, UserCircle2 } from 'lucide-react'
import type { NavItem } from '../../shared/types'

export const navGroups: { title?: string; items: NavItem[] }[] = [
  {
    items: [{ id: 'SAL-01', label: 'Dashboard', path: '/sales', icon: LayoutDashboard }],
  },
  {
    title: 'Booking',
    items: [
      { id: 'SAL-02', label: 'Booking Queue', path: '/sales/bookings', icon: Inbox, badge: 3 },
      { id: 'SAL-09', label: 'Sales Performance', path: '/sales/performance', icon: BarChart3 },
    ],
  },
  {
    title: 'Tài khoản',
    items: [
      { id: 'SAL-10', label: 'Notifications', path: '/sales/notifications', icon: Bell, badge: 2 },
      { id: 'SAL-11', label: 'Profile', path: '/sales/profile', icon: UserCircle2 },
    ],
  },
]
