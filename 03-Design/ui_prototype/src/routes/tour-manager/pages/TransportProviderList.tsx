import { useNavigate } from 'react-router-dom'
import { Plus } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import FilterBar, { FilterSelect } from '../../../shared/components/FilterBar'
import DataTable, { type Column } from '../../../shared/components/DataTable'
import StatusPill from '../../../shared/components/StatusPill'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { transportProviders } from '../data'

type Provider = (typeof transportProviders)[number]

export default function TransportProviderList() {
  const navigate = useNavigate()

  const columns: Column<Provider>[] = [
    { key: 'name', header: 'Nhà cung cấp', render: (p) => <span className="font-medium text-neutral-900">{p.name}</span> },
    { key: 'contact', header: 'Người liên hệ', render: (p) => p.contact },
    { key: 'phone', header: 'Điện thoại', render: (p) => p.phone },
    { key: 'vehicleCount', header: 'Số xe', render: (p) => p.vehicleCount },
    { key: 'status', header: 'Trạng thái', render: (p) => <StatusPill status={p.status} /> },
  ]

  return (
    <DashboardLayout roleLabel="Phạm Quang Huy" roleSubLabel="Tour Manager" navGroups={navGroups}>
      <PageHeader
        eyebrow="Tour Manager"
        title="Transport Provider List"
        description="Danh sách nhà cung cấp phương tiện vận chuyển hợp tác với hệ thống."
        actions={<Button icon={<Plus size={14} />} to="/tour-manager/transport-providers/new">Thêm nhà cung cấp</Button>}
      />
      <FilterBar placeholder="Tìm theo tên nhà cung cấp...">
        <FilterSelect label="Trạng thái" options={['ACTIVE', 'INACTIVE']} />
      </FilterBar>
      <DataTable columns={columns} rows={transportProviders} onRowClick={(p) => navigate(`/tour-manager/transport-providers/${p.id}`)} />
    </DashboardLayout>
  )
}
