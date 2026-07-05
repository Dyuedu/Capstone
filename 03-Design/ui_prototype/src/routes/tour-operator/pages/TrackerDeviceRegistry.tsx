import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import FilterBar, { FilterSelect } from '../../../shared/components/FilterBar'
import DataTable, { type Column } from '../../../shared/components/DataTable'
import StatusPill from '../../../shared/components/StatusPill'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { trackers } from '../data'
import { Plus } from 'lucide-react'

type Tracker = (typeof trackers)[number]

export default function TrackerDeviceRegistry() {
  const columns: Column<Tracker>[] = [
    { key: 'id', header: 'Mã thiết bị', render: (t) => <span className="font-medium text-neutral-900">{t.id}</span> },
    { key: 'deviceCode', header: 'Device code', render: (t) => t.deviceCode },
    { key: 'target', header: 'Đang gán cho', render: (t) => t.target },
    { key: 'battery', header: 'Pin', render: (t) => `${t.battery}%` },
    { key: 'status', header: 'Trạng thái', render: (t) => <StatusPill status={t.status} /> },
  ]

  return (
    <DashboardLayout roleLabel="Lê Văn Sơn" roleSubLabel="Tour Operator Staff" navGroups={navGroups}>
      <PageHeader
        eyebrow="Tour Operator Staff"
        title="Tracker Device Registry"
        description="Danh sách toàn bộ thiết bị định vị GPS trong kho."
        actions={<Button to="/tour-operator/trackers/register" icon={<Plus size={14} />}>Đăng ký thiết bị</Button>}
      />
      <FilterBar placeholder="Tìm theo mã thiết bị...">
        <FilterSelect label="Trạng thái" options={['ONLINE', 'OFFLINE', 'AVAILABLE']} />
      </FilterBar>
      <DataTable columns={columns} rows={trackers} />
    </DashboardLayout>
  )
}
