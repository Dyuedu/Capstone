import { useNavigate } from 'react-router-dom'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import FilterBar, { FilterSelect } from '../../../shared/components/FilterBar'
import DataTable, { type Column } from '../../../shared/components/DataTable'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { bookings } from '../../../shared/data/mockData'

type Booking = (typeof bookings)[number]

export default function BookingQueue() {
  const navigate = useNavigate()

  const columns: Column<Booking>[] = [
    { key: 'id', header: 'Mã booking', render: (b) => <span className="font-medium text-neutral-900">{b.id}</span> },
    { key: 'school', header: 'Trường', render: (b) => b.school },
    { key: 'tour', header: 'Gói tour', render: (b) => <span className="line-clamp-1 max-w-[220px]">{b.tour}</span> },
    { key: 'students', header: 'Số HS', render: (b) => b.students },
    { key: 'date', header: 'Ngày tour', render: (b) => b.date },
    { key: 'status', header: 'Trạng thái', render: (b) => <StatusPill status={b.status} /> },
  ]

  return (
    <DashboardLayout roleLabel="Trần Minh Hải" roleSubLabel="Sales Staff" navGroups={navGroups}>
      <PageHeader
        eyebrow="Sales Staff"
        title="Booking Queue"
        description="Danh sách yêu cầu đặt tour được phân công cho bạn."
      />
      <FilterBar placeholder="Tìm theo mã booking, tên trường...">
        <FilterSelect label="Trạng thái" options={['PENDING', 'IN_CONSULTATION', 'PROPOSAL_SENT', 'CONFIRMED']} />
        <FilterSelect label="Sắp xếp: Mới nhất" options={['Cũ nhất', 'Ngày tour gần nhất']} />
      </FilterBar>
      <DataTable columns={columns} rows={bookings} onRowClick={(b) => navigate(`/sales/bookings/${b.id}`)} />
    </DashboardLayout>
  )
}
