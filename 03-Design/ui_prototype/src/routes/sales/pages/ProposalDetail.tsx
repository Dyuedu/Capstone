import { useParams } from 'react-router-dom'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { bookings } from '../../../shared/data/mockData'

export default function ProposalDetail() {
  const { id } = useParams()
  const booking = bookings.find((b) => b.id === id) ?? bookings[0]

  return (
    <DashboardLayout roleLabel="Trần Minh Hải" roleSubLabel="Sales Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Booking Queue', to: '/sales/bookings' },
          { label: booking.id, to: `/sales/bookings/${booking.id}` },
          { label: 'Đề xuất' },
        ]}
        title={`Đề xuất #PRO-${booking.id.slice(-4)}`}
        actions={<StatusPill status="PROPOSAL_SENT" />}
      />
      <Card className="max-w-2xl">
        <dl className="grid gap-4 text-sm sm:grid-cols-2">
          <div><dt className="text-neutral-400">Trường</dt><dd className="mt-1 font-medium text-neutral-900">{booking.school}</dd></div>
          <div><dt className="text-neutral-400">Gói tour</dt><dd className="mt-1 font-medium text-neutral-900">{booking.tour}</dd></div>
          <div><dt className="text-neutral-400">Giá / học sinh</dt><dd className="mt-1 font-medium text-neutral-900">1.250.000đ</dd></div>
          <div><dt className="text-neutral-400">Đặt cọc</dt><dd className="mt-1 font-medium text-neutral-900">30%</dd></div>
          <div><dt className="text-neutral-400">Hạn thanh toán</dt><dd className="mt-1 font-medium text-neutral-900">01/08/2026</dd></div>
          <div><dt className="text-neutral-400">Hiệu lực đến</dt><dd className="mt-1 font-medium text-neutral-900">08/07/2026</dd></div>
        </dl>
        <p className="mt-5 rounded-lg bg-neutral-50 p-3 text-xs text-neutral-500">
          Đang chờ đại diện nhà trường phản hồi. Đề xuất sẽ tự động chuyển VOID nếu hết hạn hiệu lực mà chưa được phản hồi.
        </p>
      </Card>
    </DashboardLayout>
  )
}
