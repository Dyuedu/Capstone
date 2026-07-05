import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { AlertCircle } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { bookings, operationPlan } from '../data'

export default function ConfirmStudentCount() {
  const { id } = useParams()
  const booking = bookings.find((b) => b.id === id) ?? bookings[0]
  const [count, setCount] = useState(operationPlan.expectedStudents)

  return (
    <DashboardLayout roleLabel="Vũ Kim Ngân" roleSubLabel="School Representative" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Booking List', to: '/school-rep/bookings' },
          { label: booking.id, to: `/school-rep/bookings/${booking.id}` },
          { label: operationPlan.id, to: `/school-rep/bookings/${booking.id}/plan` },
          { label: 'Xác nhận số HS' },
        ]}
        title="Xác nhận Số lượng Học sinh Cuối cùng"
        description={`${booking.tour} · Ngày tour ${booking.date}`}
      />
      <Card className="max-w-xl">
        <label className="block">
          <span className="mb-1.5 block text-xs font-medium text-neutral-500">Số học sinh dự kiến ban đầu</span>
          <input disabled value={operationPlan.expectedStudents} className="w-full rounded-xl border border-neutral-200 bg-neutral-50 px-4 py-2.5 text-sm text-neutral-500" />
        </label>
        <label className="mt-4 block">
          <span className="mb-1.5 block text-xs font-medium text-neutral-500">Số học sinh chính thức tham gia tour</span>
          <input
            type="number"
            min={0}
            value={count}
            onChange={(e) => setCount(Number(e.target.value))}
            className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none"
          />
        </label>

        <p className="mt-4 flex items-start gap-2 text-xs text-neutral-500">
          <AlertCircle size={14} className="mt-0.5 shrink-0 text-amber-500" />
          Sau khi xác nhận, số lượng học sinh sẽ được gửi cho Tour Operator để khóa kế hoạch vận hành (BR-55). Không thể chỉnh sửa số lượng sau khi plan bị khóa.
        </p>

        <div className="mt-5 flex gap-2">
          <Button to={`/school-rep/bookings/${booking.id}`}>Xác nhận số lượng</Button>
          <Button to={`/school-rep/bookings/${booking.id}/plan`} variant="ghost">Huỷ</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
