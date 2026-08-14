import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { Calendar, ClipboardList, MapPin, Users } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Tabs from '../../../shared/components/Tabs'
import Card from '../../../shared/components/Card'
import StatusPill from '../../../shared/components/StatusPill'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { tourInstances, students } from '../data'

const TABS = ['Thông tin', 'Danh sách học sinh', 'Kế hoạch vận hành']

export default function TourDetail() {
  const { id } = useParams()
  const tour = tourInstances.find((t) => t.id === id) ?? tourInstances[0]
  const [tab, setTab] = useState(TABS[0])

  const canPlan = tour.status === 'CONFIRMED' || tour.status === 'READY'

  return (
    <DashboardLayout roleLabel="Lê Văn Sơn" roleSubLabel="Tour Operator Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[{ label: 'Tour được phân công', to: '/tour-operator/tours' }, { label: tour.id }]}
        title={tour.tour}
        description={`${tour.school} · ${tour.students} học sinh · Khởi hành ${tour.date}`}
        actions={
          <>
            <StatusPill status={tour.status} />
            <Button to={`/tour-operator/tours/${tour.id}/plan`} size="sm">Kế hoạch vận hành</Button>
          </>
        }
      />

      <Tabs tabs={TABS} active={tab} onChange={setTab} />

      <div className="mt-6">
        {tab === 'Thông tin' && (
          <div className="grid gap-4 sm:grid-cols-2">
            <Card>
              <p className="flex items-center gap-2 text-xs font-medium uppercase tracking-wide text-neutral-400">
                <Calendar size={13} /> Thông tin tour
              </p>
              <div className="mt-3 space-y-2 text-sm text-neutral-700">
                <p>Gói tour: <span className="font-medium">{tour.tour}</span></p>
                <p>Ngày khởi hành: <span className="font-medium">{tour.date}</span></p>
                <p>Nhân viên vận hành: <span className="font-medium">{tour.operator}</span></p>
              </div>
            </Card>
            <Card>
              <p className="flex items-center gap-2 text-xs font-medium uppercase tracking-wide text-neutral-400">
                <Users size={13} /> Thông tin booking
              </p>
              <div className="mt-3 space-y-2 text-sm text-neutral-700">
                <p>Trường: <span className="font-medium">{tour.school}</span></p>
                <p>Số học sinh dự kiến: <span className="font-medium">{tour.students}</span></p>
                <p>Trạng thái tour: <StatusPill status={tour.status} /></p>
              </div>
            </Card>
            {!canPlan && tour.status !== 'LIVE' && (
              <Card className="sm:col-span-2 bg-neutral-50">
                <p className="flex items-center gap-2 text-xs text-neutral-500">
                  <MapPin size={13} /> Chỉ có thể tạo/chỉnh kế hoạch vận hành khi tour ở trạng thái CONFIRMED (BR-30).
                </p>
              </Card>
            )}
          </div>
        )}

        {tab === 'Danh sách học sinh' && (
          <Card padded={false}>
            <div className="flex items-center justify-between border-b border-neutral-100 px-5 py-3">
              <p className="text-sm font-semibold text-neutral-900">Sĩ số dự kiến: {tour.students} học sinh</p>
              <span className="text-xs text-neutral-400">Nguồn: roster nhà trường upload</span>
            </div>
            <div className="divide-y divide-neutral-100">
              {students.map((s) => (
                <div key={s.id} className="flex items-center justify-between px-5 py-3.5 text-sm">
                  <div>
                    <p className="font-medium text-neutral-900">{s.name}</p>
                    <p className="text-xs text-neutral-400">{s.id} · Lớp {s.class}</p>
                  </div>
                  <StatusPill status={s.face} />
                </div>
              ))}
            </div>
          </Card>
        )}

        {tab === 'Kế hoạch vận hành' && (
          <Card>
            <div className="flex items-center justify-between">
              <div>
                <p className="flex items-center gap-2 text-sm font-semibold text-neutral-900">
                  <ClipboardList size={15} /> Kế hoạch vận hành
                </p>
                <p className="mt-1 text-xs text-neutral-500">
                  {canPlan ? 'Tạo hoặc tiếp tục hoàn thiện các thành phần kế hoạch.' : 'Xem tiến độ kế hoạch đã lập cho tour này.'}
                </p>
              </div>
              <Button to={`/tour-operator/tours/${tour.id}/plan`} size="sm">Mở kế hoạch</Button>
            </div>
          </Card>
        )}
      </div>
    </DashboardLayout>
  )
}
