import {
  AlertTriangle,
  Bell,
  Building2,
  FileCheck2,
  LayoutDashboard,
  ListChecks,
  Radio,
  Truck,
} from 'lucide-react'
import type { NavItem } from '../../shared/types'

export const navGroups: { title?: string; items: NavItem[] }[] = [
  {
    items: [{ id: 'TM-01', label: 'Dashboard', path: '/tour-manager', icon: LayoutDashboard }],
  },
  {
    title: 'Duyệt',
    items: [
      { id: 'TM-02', label: 'Pending Contracts', path: '/tour-manager/contracts', icon: FileCheck2, badge: 1 },
      { id: 'TM-10', label: 'Operation Plan Review', path: '/tour-manager/plans', icon: ListChecks, badge: 2 },
    ],
  },
  {
    title: 'Đối tác',
    items: [
      { id: 'TM-05', label: 'Transport Providers', path: '/tour-manager/transport-providers', icon: Truck },
      { id: 'TM-07', label: 'Destination Partners', path: '/tour-manager/destination-partners', icon: Building2 },
    ],
  },
  {
    title: 'Vận hành',
    items: [
      { id: 'TM-12', label: 'Live Operations', path: '/tour-manager/live', icon: Radio },
      { id: 'TM-13', label: 'Incident Management', path: '/tour-manager/incidents', icon: AlertTriangle, badge: 1 },
    ],
  },
  {
    title: 'Khác',
    items: [{ id: 'TM-16', label: 'Notifications', path: '/tour-manager/notifications', icon: Bell, badge: 1 }],
  },
]
