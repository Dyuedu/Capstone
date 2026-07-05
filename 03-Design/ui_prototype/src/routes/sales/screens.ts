export type ScreenEntry = { id: string; label: string; path: string }

export const salesScreens: ScreenEntry[] = [
  { id: 'SAL-01', label: 'Dashboard', path: '/sales' },
  { id: 'SAL-02', label: 'Booking Queue', path: '/sales/bookings' },
  { id: 'SAL-03', label: 'Booking Detail', path: '/sales/bookings/BK-2601' },
  { id: 'SAL-04', label: 'Update Booking', path: '/sales/bookings/BK-2601/update' },
  { id: 'SAL-05', label: 'Create Proposal', path: '/sales/bookings/BK-2601/proposal/new' },
  { id: 'SAL-06', label: 'Proposal Detail', path: '/sales/bookings/BK-2601/proposal' },
  { id: 'SAL-07', label: 'Upload Contract', path: '/sales/bookings/BK-2601/contract/upload' },
  { id: 'SAL-08', label: 'Submit for Approval', path: '/sales/bookings/BK-2601/contract/submit' },
  { id: 'SAL-09', label: 'Sales Performance', path: '/sales/performance' },
  { id: 'SAL-10', label: 'Notification Center', path: '/sales/notifications' },
  { id: 'SAL-11', label: 'Profile', path: '/sales/profile' },
]
