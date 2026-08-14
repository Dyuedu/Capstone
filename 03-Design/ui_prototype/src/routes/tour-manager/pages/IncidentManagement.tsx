import { useNavigate } from 'react-router-dom'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import FilterBar, { FilterSelect } from '../../../shared/components/FilterBar'
import DataTable, { type Column } from '../../../shared/components/DataTable'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { incidents } from '../data'

type Incident = (typeof incidents)[number]

const SEVERITY_ORDER: Record<string, number> = { CRITICAL: 0, HIGH: 1, MEDIUM: 2, LOW: 3 }

export default function IncidentManagement() {
  const navigate = useNavigate()
  const sorted = [...incidents].sort((a, b) => SEVERITY_ORDER[a.severity] - SEVERITY_ORDER[b.severity])

  const columns: Column<Incident>[] = [
    { key: 'id', header: 'Mã sự cố', render: (i) => <span className="font-medium text-neutral-900">{i.id}</span> },
    { key: 'type', header: 'Loại sự cố', render: (i) => i.type.replaceAll('_', ' ') },
    { key: 'severity', header: 'Mức độ', render: (i) => <StatusPill status={i.severity} /> },
    { key: 'tour', header: 'Tour', render: (i) => i.tour },
    { key: 'location', header: 'Vị trí', render: (i) => <span className="line-clamp-1 max-w-[200px]">{i.location}</span> },
    { key: 'time', header: 'Thời gian', render: (i) => i.time },
    { key: 'status', header: 'Trạng thái', render: (i) => <StatusPill status={i.status} /> },
  ]

  return (
    <DashboardLayout roleLabel="Phạm Quang Huy" roleSubLabel="Tour Manager" navGroups={navGroups}>
      <PageHeader
        eyebrow="Tour Manager"
        title="Incident Management"
        description="Danh sách sự cố sắp xếp theo mức độ nghiêm trọng: CRITICAL → HIGH → MEDIUM → LOW."
      />
      <FilterBar placeholder="Tìm theo mã sự cố, vị trí...">
        <FilterSelect label="Mức độ" options={['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']} />
        <FilterSelect label="Trạng thái" options={['ACKNOWLEDGED', 'ESCALATED', 'RESOLVED']} />
      </FilterBar>
      <DataTable columns={columns} rows={sorted} onRowClick={(i) => navigate(`/tour-manager/incidents/${i.id}`)} />
    </DashboardLayout>
  )
}
