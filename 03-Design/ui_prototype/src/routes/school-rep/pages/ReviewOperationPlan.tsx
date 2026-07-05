import { useParams } from 'react-router-dom'
import { Bus, MapPin, UserCheck } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { bookings, operationPlan } from '../data'

export default function ReviewOperationPlan() {
  const { id } = useParams()
  const booking = bookings.find((b) => b.id === id) ?? bookings[0]

  return (
    <DashboardLayout roleLabel="Vũ Kim Ngân" roleSubLabel="School Representative" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Booking List', to: '/school-rep/bookings' },
          { label: booking.id, to: `/school-rep/bookings/${booking.id}` },
          { label: 'Kế hoạch vận hành' },
        ]}
        title={`Kế hoạch vận hành #${operationPlan.id}`}
        description={`Chuẩn bị bởi ${operationPlan.operator} · ${booking.tour}`}
        actions={
          <>
            <StatusPill status={operationPlan.studentCountLocked ? 'LOCKED' : 'READY'} />
            {!operationPlan.studentCountLocked && (
              <Button to={`/school-rep/bookings/${booking.id}/plan/confirm`} size="sm">
                Xác nhận số học sinh
              </Button>
            )}
          </>
        }
      />

      <div className="grid gap-6 lg:grid-cols-[1.6fr_1fr]">
        <Card>
          <p className="flex items-center gap-2 text-sm font-semibold text-neutral-900">
            <MapPin size={15} /> Lịch trình chi tiết
          </p>
          <div className="mt-4 space-y-4">
            {operationPlan.itinerary.map((item, i) => (
              <div key={i} className="flex gap-3 text-sm">
                <span className="flex h-6 w-14 shrink-0 items-center justify-center rounded-full bg-neutral-100 text-xs font-semibold text-neutral-600">
                  {item.time}
                </span>
                <p className="text-neutral-600">{item.activity}</p>
              </div>
            ))}
          </div>
        </Card>

        <div className="space-y-4">
          <Card>
            <p className="flex items-center gap-2 text-xs font-medium uppercase tracking-wide text-neutral-400">
              <Bus size={13} /> Phương tiện
            </p>
            <div className="mt-3 space-y-1.5 text-sm text-neutral-700">
              <p>Biển số: <span className="font-medium">{operationPlan.vehicle.plate}</span></p>
              <p>Loại xe: <span className="font-medium">{operationPlan.vehicle.type}</span></p>
              <p>Đơn vị vận tải: <span className="font-medium">{operationPlan.vehicle.provider}</span></p>
            </div>
          </Card>
          <Card>
            <p className="flex items-center gap-2 text-xs font-medium uppercase tracking-wide text-neutral-400">
              <UserCheck size={13} /> Hướng dẫn viên
            </p>
            <div className="mt-3 space-y-1.5 text-sm text-neutral-700">
              <p>Họ tên: <span className="font-medium">{operationPlan.guide.name}</span></p>
              <p>Điện thoại: <span className="font-medium">{operationPlan.guide.phone}</span></p>
              <p>Kinh nghiệm: <span className="font-medium">{operationPlan.guide.experience}</span></p>
            </div>
          </Card>
          <p className="text-xs text-neutral-400">
            Kế hoạch chỉ mang tính tham khảo cho đến khi số học sinh được xác nhận và plan bị khóa (BR-55).
          </p>
        </div>
      </div>
    </DashboardLayout>
  )
}
