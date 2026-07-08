import { useParams } from 'react-router-dom'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { bookings } from '../../../shared/data/mockData'

export default function UpdateBooking() {
  const { id } = useParams()
  const booking = bookings.find((b) => b.id === id) ?? bookings[0]

  return (
    <DashboardLayout roleLabel="Trần Minh Hải" roleSubLabel="Sales Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Booking Queue', to: '/sales/bookings' },
          { label: booking.id, to: `/sales/bookings/${booking.id}` },
          { label: 'Cập nhật' },
        ]}
        title="Cập nhật Booking"
        description="Ghi nhận kết quả tư vấn và chuyển trạng thái booking."
      />
      <Card className="max-w-2xl">
        <div className="grid gap-4 sm:grid-cols-2">
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Trạng thái hiện tại</span>
            <input disabled value={booking.status.replaceAll('_', ' ')} className="w-full rounded-xl border border-neutral-200 bg-neutral-50 px-4 py-2.5 text-sm capitalize text-neutral-500" />
          </label>
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Chuyển sang trạng thái</span>
            <select className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none">
              <option>IN_CONSULTATION</option>
              <option>PROPOSAL_SENT</option>
            </select>
          </label>
        </div>
        <label className="mt-4 block">
          <span className="mb-1.5 block text-xs font-medium text-neutral-500">Ghi chú tư vấn</span>
          <textarea
            rows={4}
            className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none"
            placeholder="Đã liên hệ trường xác nhận số học sinh dự kiến, chờ xác nhận ngày tour chính thức..."
          />
        </label>
        <div className="mt-5 flex gap-2">
          <Button to={`/sales/bookings/${booking.id}`}>Lưu thay đổi</Button>
          <Button to={`/sales/bookings/${booking.id}`} variant="ghost">Huỷ</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
