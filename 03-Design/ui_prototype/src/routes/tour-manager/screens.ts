export type ScreenEntry = { id: string; label: string; path: string }

export const tourManagerScreens: ScreenEntry[] = [
  { id: 'TM-01', label: 'Dashboard', path: '/tour-manager' },
  { id: 'TM-02', label: 'Pending Contracts', path: '/tour-manager/contracts' },
  { id: 'TM-03', label: 'Contract Review', path: '/tour-manager/contracts/CTR-330' },
  { id: 'TM-04', label: 'Confirm Tour Instance', path: '/tour-manager/contracts/CTR-330/confirm' },
  { id: 'TM-05', label: 'Transport Provider List', path: '/tour-manager/transport-providers' },
  { id: 'TM-06', label: 'Transport Provider Detail', path: '/tour-manager/transport-providers/TRP-01' },
  { id: 'TM-07', label: 'Destination Partner List', path: '/tour-manager/destination-partners' },
  { id: 'TM-08', label: 'Destination Partner Detail', path: '/tour-manager/destination-partners/DES-01' },
  { id: 'TM-09', label: 'Assign Operator Staff', path: '/tour-manager/contracts/CTR-330/assign-operator' },
  { id: 'TM-10', label: 'Operation Plan Review', path: '/tour-manager/plans' },
  { id: 'TM-11', label: 'Approve/Return Plan', path: '/tour-manager/plans/OP-118' },
  { id: 'TM-12', label: 'Live Operations Dashboard', path: '/tour-manager/live' },
  { id: 'TM-13', label: 'Incident Management', path: '/tour-manager/incidents' },
  { id: 'TM-14', label: 'Incident Detail', path: '/tour-manager/incidents/INC-501' },
  { id: 'TM-15', label: 'Operation Report', path: '/tour-manager/reports/TI-1803' },
  { id: 'TM-16', label: 'Notification Center', path: '/tour-manager/notifications' },
]
