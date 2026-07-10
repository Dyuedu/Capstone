import { useParams } from 'react-router-dom'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { bookings } from '../../../shared/data/mockData'

export default function CreateProposal() {
  const { id } = useParams()
  const booking = bookings.find((b) => b.id === id) ?? bookings[0]

  return (
    <DashboardLayout roleLabel="Trần Minh Hải" roleSubLabel="Sales Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Booking Queue', to: '/sales/bookings' },
          { label: booking.id, to: `/sales/bookings/${booking.id}` },
          { label: 'Tạo đề xuất' },
        ]}
        title="Tạo Đề xuất / Báo giá"
        description={`Dành cho ${booking.school} · ${booking.tour}`}
      />
      <Card className="max-w-2xl">
        <div className="grid gap-4 sm:grid-cols-2">
          <label className="block sm:col-span-2">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Tham chiếu gói tour</span>
            <input disabled value={booking.tour} className="w-full rounded-xl border border-neutral-200 bg-neutral-50 px-4 py-2.5 text-sm text-neutral-500" />
          </label>
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Giá ước tính / học sinh</span>
            <input className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" placeholder="1.250.000đ" />
          </label>
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Đặt cọc yêu cầu</span>
            <input className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" placeholder="30%" />
          </label>
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Hạn thanh toán</span>
            <input type="date" className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
          </label>
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Thời hạn hiệu lực đề xuất</span>
            <select className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none">
              <option>7 ngày</option>
              <option>14 ngày</option>
            </select>
          </label>
          <label className="block sm:col-span-2">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Điều khoản thanh toán</span>
            <textarea rows={3} className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" placeholder="Đặt cọc 30% trong 3 ngày sau khi ký, phần còn lại thanh toán trước ngày khởi hành 7 ngày." />
          </label>
        </div>
        <p className="mt-3 text-xs text-neutral-400">Chỉ 1 đề xuất active tại một thời điểm cho mỗi booking (BR-10).</p>
        <div className="mt-5 flex gap-2">
          <Button to={`/sales/bookings/${booking.id}/proposal`}>Gửi đề xuất</Button>
          <Button to={`/sales/bookings/${booking.id}`} variant="ghost">Huỷ</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
