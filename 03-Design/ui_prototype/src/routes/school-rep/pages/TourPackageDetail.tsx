import { useParams } from 'react-router-dom'
import { CalendarDays, MapPin, Users, Wallet } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { publishedTourPackages } from '../data'

const SAMPLE_ITINERARY = [
  { day: 1, plan: 'Di chuyển đến điểm đến, tham quan khu vực chính, ăn trưa, hoạt động trải nghiệm buổi chiều, về trường.' },
  { day: 2, plan: 'Hoạt động ngoài trời theo chủ đề, giao lưu văn nghệ, trả phòng và khởi hành về trường.' },
]

export default function TourPackageDetail() {
  const { id } = useParams()
  const tour = publishedTourPackages.find((t) => t.id === id) ?? publishedTourPackages[0]

  return (
    <DashboardLayout roleLabel="Vũ Kim Ngân" roleSubLabel="School Representative" navGroups={navGroups}>
      <PageHeader
        crumbs={[{ label: 'Browse Tour Packages', to: '/school-rep/tours' }, { label: tour.id }]}
        title={tour.name}
        description={`${tour.destination} · ${tour.days} ngày · ${tour.grade}`}
        actions={
          <>
            <StatusPill status={tour.status} />
            <Button to={`/school-rep/tours/${tour.id}/book`}>Gửi yêu cầu đặt tour</Button>
          </>
        }
      />

      <div className="grid gap-6 lg:grid-cols-[1.6fr_1fr]">
        <div className="space-y-6">
          <Card padded={false} className="overflow-hidden">
            <img src={tour.image} alt={tour.name} className="h-64 w-full object-cover" />
          </Card>

          <Card>
            <p className="text-sm font-semibold text-neutral-900">Lịch trình dự kiến</p>
            <div className="mt-4 space-y-4">
              {SAMPLE_ITINERARY.slice(0, tour.days).map((d) => (
                <div key={d.day} className="flex gap-3 text-sm">
                  <span className="flex h-6 w-14 shrink-0 items-center justify-center rounded-full bg-neutral-100 text-xs font-semibold text-neutral-600">
                    Ngày {d.day}
                  </span>
                  <p className="text-neutral-600">{d.plan}</p>
                </div>
              ))}
            </div>
          </Card>
        </div>

        <div className="space-y-4">
          <Card>
            <p className="text-xs font-medium uppercase tracking-wide text-neutral-400">Thông tin gói tour</p>
            <dl className="mt-3 space-y-3 text-sm">
              <div className="flex items-center justify-between">
                <dt className="flex items-center gap-1.5 text-neutral-500"><Wallet size={13} /> Giá / học sinh</dt>
                <dd className="font-medium text-neutral-900">{tour.price}</dd>
              </div>
              <div className="flex items-center justify-between">
                <dt className="flex items-center gap-1.5 text-neutral-500"><CalendarDays size={13} /> Thời lượng</dt>
                <dd className="font-medium text-neutral-900">{tour.days} ngày</dd>
              </div>
              <div className="flex items-center justify-between">
                <dt className="flex items-center gap-1.5 text-neutral-500"><Users size={13} /> Sức chứa tối đa</dt>
                <dd className="font-medium text-neutral-900">{tour.capacity} học sinh</dd>
              </div>
              <div className="flex items-center justify-between">
                <dt className="flex items-center gap-1.5 text-neutral-500"><MapPin size={13} /> Điểm đến</dt>
                <dd className="font-medium text-neutral-900">{tour.destination}</dd>
              </div>
            </dl>
          </Card>
          <p className="text-xs text-neutral-400">
            Chỉ các gói tour ở trạng thái Published mới hiển thị và có thể đặt (BR-04).
          </p>
        </div>
      </div>
    </DashboardLayout>
  )
}
