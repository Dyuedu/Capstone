export type ScreenEntry = { id: string; label: string; path: string }

export const tourOperatorScreens: ScreenEntry[] = [
  { id: 'OPS-01', label: 'Dashboard', path: '/tour-operator' },
  { id: 'OPS-02', label: 'Assigned Tour List', path: '/tour-operator/tours' },
  { id: 'OPS-03', label: 'Tour Detail', path: '/tour-operator/tours/TI-1801' },
  { id: 'OPS-04', label: 'Create Operation Plan', path: '/tour-operator/tours/TI-1801/plan' },
  { id: 'OPS-05', label: 'Prepare Itinerary', path: '/tour-operator/tours/TI-1801/plan/itinerary' },
  { id: 'OPS-06', label: 'Assign Vehicle', path: '/tour-operator/tours/TI-1801/plan/vehicle' },
  { id: 'OPS-07', label: 'Assign Tour Guide', path: '/tour-operator/tours/TI-1801/plan/guide' },
  { id: 'OPS-08', label: 'Assign Vehicle Tracker', path: '/tour-operator/tours/TI-1801/plan/tracker' },
  { id: 'OPS-09', label: 'Individual Tracker Plan', path: '/tour-operator/tours/TI-1801/plan/individual-tracker' },
  { id: 'OPS-10', label: 'Prepare Attendance List', path: '/tour-operator/tours/TI-1801/plan/attendance' },
  { id: 'OPS-11', label: 'Submit Plan', path: '/tour-operator/tours/TI-1801/plan/submit' },
  { id: 'OPS-12', label: 'Update Plan', path: '/tour-operator/tours/TI-1804/plan/update' },
  { id: 'OPS-13', label: 'Lock Plan', path: '/tour-operator/tours/TI-1801/plan/lock' },
  { id: 'OPS-14', label: 'Tour Live Dashboard', path: '/tour-operator/tours/TI-1802/live' },
  { id: 'OPS-15', label: 'Media Review Queue', path: '/tour-operator/media-review' },
  { id: 'OPS-16', label: 'Operation Report Draft', path: '/tour-operator/tours/TI-1803/report/draft' },
  { id: 'OPS-17', label: 'Generate Report', path: '/tour-operator/tours/TI-1803/report/generate' },
  { id: 'OPS-18', label: 'Tour Package Management', path: '/tour-operator/packages' },
  { id: 'OPS-19', label: 'Tracker Device Registry', path: '/tour-operator/trackers' },
  { id: 'OPS-20', label: 'Register Tracker', path: '/tour-operator/trackers/register' },
]
