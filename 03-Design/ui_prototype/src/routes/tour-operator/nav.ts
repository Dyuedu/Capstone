import { LayoutDashboard, MapPinned, Package, Radio, ImageIcon } from 'lucide-react'
import type { NavItem } from '../../shared/types'

export const navGroups: { title?: string; items: NavItem[] }[] = [
  {
    items: [{ id: 'OPS-01', label: 'Dashboard', path: '/tour-operator', icon: LayoutDashboard }],
  },
  {
    title: 'Tour',
    items: [
      { id: 'OPS-02', label: 'Tour được phân công', path: '/tour-operator/tours', icon: MapPinned },
    ],
  },
  {
    title: 'Quản lý',
    items: [
      { id: 'OPS-18', label: 'Quản lý gói tour', path: '/tour-operator/packages', icon: Package },
      { id: 'OPS-19', label: 'Thiết bị Tracker', path: '/tour-operator/trackers', icon: Radio },
      { id: 'OPS-15', label: 'Duyệt Media', path: '/tour-operator/media-review', icon: ImageIcon, badge: 1 },
    ],
  },
]
