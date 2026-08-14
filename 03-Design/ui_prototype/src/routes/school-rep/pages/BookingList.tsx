import { useNavigate } from 'react-router-dom'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import FilterBar, { FilterSelect } from '../../../shared/components/FilterBar'
import DataTable, { type Column } from '../../../shared/components/DataTable'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { myBookings } from '../data'

type Booking = (typeof myBookings)[number]

export default function BookingList() {
  const navigate = useNavigate()

  const columns: Column<Booking>[] = [
    { key: 'id', header: 'Mã booking', render: (b) => <span className="font-medium text-neutral-900">{b.id}</span> },
    { key: 'tour', header: 'Gói tour', render: (b) => <span className="line-clamp-1 max-w-[220px]">{b.tour}</span> },
    { key: 'students', header: 'Số HS', render: (b) => b.students },
    { key: 'date', header: 'Ngày tour', render: (b) => b.date },
    { key: 'sales', header: 'Nhân viên phụ trách', render: (b) => b.sales },
    { key: 'status', header: 'Trạng thái', render: (b) => <StatusPill status={b.status} /> },
  ]

  return (
    <DashboardLayout roleLabel="Vũ Kim Ngân" roleSubLabel="School Representative" navGroups={navGroups}>
      <PageHeader
        eyebrow="Tour & Booking"
        title="Booking List"
        description="Toàn bộ yêu cầu đặt tour của THCS Nguyễn Trãi."
      />
      <FilterBar placeholder="Tìm theo mã booking, tên gói tour...">
        <FilterSelect
          label="Trạng thái"
          options={['DRAFT', 'PENDING', 'IN_CONSULTATION', 'PROPOSAL_SENT', 'CONTRACT_UPLOADED', 'CONFIRMED', 'COMPLETED']}
        />
        <FilterSelect label="Sắp xếp: Mới nhất" options={['Cũ nhất', 'Ngày tour gần nhất']} />
      </FilterBar>
      {myBookings.length > 0 ? (
        <DataTable columns={columns} rows={myBookings} onRowClick={(b) => navigate(`/school-rep/bookings/${b.id}`)} />
      ) : (
        <p className="text-sm text-neutral-500">Trường bạn chưa có booking nào.</p>
      )}
    </DashboardLayout>
  )
}
