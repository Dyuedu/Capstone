export type ScreenEntry = { id: string; label: string; path: string }

export const schoolRepScreens: ScreenEntry[] = [
  { id: 'SCH-01', label: 'Dashboard', path: '/school-rep' },
  { id: 'SCH-02', label: 'Browse Tour Packages', path: '/school-rep/tours' },
  { id: 'SCH-03', label: 'Tour Package Detail', path: '/school-rep/tours/TP-02' },
  { id: 'SCH-04', label: 'Create Booking Request', path: '/school-rep/tours/TP-02/book' },
  { id: 'SCH-05', label: 'Booking List', path: '/school-rep/bookings' },
  { id: 'SCH-06', label: 'Booking Detail', path: '/school-rep/bookings/BK-2601' },
  { id: 'SCH-07', label: 'Upload Student Roster', path: '/school-rep/bookings/BK-2601/roster/upload' },
  { id: 'SCH-08', label: 'Roster Validation Result', path: '/school-rep/bookings/BK-2601/roster/result' },
  { id: 'SCH-09', label: 'Proposal Review', path: '/school-rep/bookings/BK-2601/proposal' },
  { id: 'SCH-10', label: 'Accept/Reject Proposal', path: '/school-rep/bookings/BK-2601/proposal/decide' },
  { id: 'SCH-11', label: 'Request Teacher Accounts', path: '/school-rep/teacher-accounts' },
  { id: 'SCH-12', label: 'Review Operation Plan', path: '/school-rep/bookings/BK-2604/plan' },
  { id: 'SCH-13', label: 'Confirm Student Count', path: '/school-rep/bookings/BK-2604/plan/confirm' },
  { id: 'SCH-14', label: 'Submit Tour Feedback', path: '/school-rep/bookings/BK-2605/feedback' },
  { id: 'SCH-15', label: 'Notification Center', path: '/school-rep/notifications' },
  { id: 'SCH-16', label: 'Profile', path: '/school-rep/profile' },
]
