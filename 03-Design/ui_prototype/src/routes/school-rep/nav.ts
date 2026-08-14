import { Bell, Compass, LayoutDashboard, ListChecks, UserCircle2, UserPlus } from 'lucide-react'
import type { NavItem } from '../../shared/types'

export const navGroups: { title?: string; items: NavItem[] }[] = [
  {
    items: [{ id: 'SCH-01', label: 'Dashboard', path: '/school-rep', icon: LayoutDashboard }],
  },
  {
    title: 'Tour & Booking',
    items: [
      { id: 'SCH-02', label: 'Browse Tour Packages', path: '/school-rep/tours', icon: Compass },
      { id: 'SCH-05', label: 'Booking List', path: '/school-rep/bookings', icon: ListChecks },
      { id: 'SCH-11', label: 'Request Teacher Accounts', path: '/school-rep/teacher-accounts', icon: UserPlus },
    ],
  },
  {
    title: 'Tài khoản',
    items: [
      { id: 'SCH-15', label: 'Notifications', path: '/school-rep/notifications', icon: Bell, badge: 3 },
      { id: 'SCH-16', label: 'Profile', path: '/school-rep/profile', icon: UserCircle2 },
    ],
  },
]
