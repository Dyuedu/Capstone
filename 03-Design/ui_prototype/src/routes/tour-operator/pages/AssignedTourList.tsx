import { useNavigate } from 'react-router-dom'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import FilterBar, { FilterSelect } from '../../../shared/components/FilterBar'
import DataTable, { type Column } from '../../../shared/components/DataTable'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { tourInstances } from '../data'

type TourInstance = (typeof tourInstances)[number]

export default function AssignedTourList() {
  const navigate = useNavigate()

  const columns: Column<TourInstance>[] = [
    { key: 'id', header: 'Mã tour', render: (t) => <span className="font-medium text-neutral-900">{t.id}</span> },
    { key: 'tour', header: 'Gói tour', render: (t) => <span className="line-clamp-1 max-w-[220px]">{t.tour}</span> },
    { key: 'school', header: 'Trường', render: (t) => t.school },
    { key: 'students', header: 'Số HS', render: (t) => t.students },
    { key: 'date', header: 'Ngày khởi hành', render: (t) => t.date },
    { key: 'status', header: 'Trạng thái', render: (t) => <StatusPill status={t.status} /> },
  ]

  return (
    <DashboardLayout roleLabel="Lê Văn Sơn" roleSubLabel="Tour Operator Staff" navGroups={navGroups}>
      <PageHeader
        eyebrow="Tour Operator Staff"
        title="Tour được phân công"
        description="Danh sách tour bạn phụ trách vận hành, từ khâu lập kế hoạch đến báo cáo."
      />
      <FilterBar placeholder="Tìm theo mã tour, tên trường...">
        <FilterSelect label="Trạng thái" options={['CONFIRMED', 'READY', 'LIVE', 'COMPLETED']} />
        <FilterSelect label="Sắp xếp: Ngày gần nhất" options={['Ngày xa nhất', 'Mã tour']} />
      </FilterBar>
      <DataTable columns={columns} rows={tourInstances} onRowClick={(t) => navigate(`/tour-operator/tours/${t.id}`)} />
    </DashboardLayout>
  )
}
