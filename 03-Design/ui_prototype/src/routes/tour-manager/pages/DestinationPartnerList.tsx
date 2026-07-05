import { useNavigate } from 'react-router-dom'
import { Plus } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import FilterBar, { FilterSelect } from '../../../shared/components/FilterBar'
import DataTable, { type Column } from '../../../shared/components/DataTable'
import StatusPill from '../../../shared/components/StatusPill'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { destinationPartners } from '../data'

type Partner = (typeof destinationPartners)[number]

export default function DestinationPartnerList() {
  const navigate = useNavigate()

  const columns: Column<Partner>[] = [
    { key: 'name', header: 'Đối tác điểm đến', render: (p) => <span className="font-medium text-neutral-900">{p.name}</span> },
    { key: 'location', header: 'Địa điểm', render: (p) => p.location },
    { key: 'contact', header: 'Liên hệ', render: (p) => p.contact },
    { key: 'activeTours', header: 'Tour đang hoạt động', render: (p) => p.activeTours },
    { key: 'status', header: 'Trạng thái', render: (p) => <StatusPill status={p.status} /> },
  ]

  return (
    <DashboardLayout roleLabel="Phạm Quang Huy" roleSubLabel="Tour Manager" navGroups={navGroups}>
      <PageHeader
        eyebrow="Tour Manager"
        title="Destination Partner List"
        description="Danh sách đối tác điểm đến hợp tác tổ chức trải nghiệm cho học sinh."
        actions={<Button icon={<Plus size={14} />} to="/tour-manager/destination-partners/new">Thêm đối tác</Button>}
      />
      <FilterBar placeholder="Tìm theo tên đối tác, địa điểm...">
        <FilterSelect label="Trạng thái" options={['ACTIVE', 'INACTIVE']} />
      </FilterBar>
      <DataTable columns={columns} rows={destinationPartners} onRowClick={(p) => navigate(`/tour-manager/destination-partners/${p.id}`)} />
    </DashboardLayout>
  )
}
