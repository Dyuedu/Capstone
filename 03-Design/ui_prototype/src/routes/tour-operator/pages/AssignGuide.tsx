import { useParams } from 'react-router-dom'
import { CheckCircle2 } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { tourInstances, guides } from '../data'

export default function AssignGuide() {
  const { id } = useParams()
  const tour = tourInstances.find((t) => t.id === id) ?? tourInstances[0]

  return (
    <DashboardLayout roleLabel="Lê Văn Sơn" roleSubLabel="Tour Operator Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Tour được phân công', to: '/tour-operator/tours' },
          { label: tour.id, to: `/tour-operator/tours/${tour.id}` },
          { label: 'Kế hoạch vận hành', to: `/tour-operator/tours/${tour.id}/plan` },
          { label: 'Phân công HDV' },
        ]}
        title="Phân công hướng dẫn viên"
        description={`Kiểm tra hướng dẫn viên còn trống lịch vào ngày ${tour.date} (BR-33), không trùng phân công.`}
      />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {guides.map((g) => {
          const selectable = g.status === 'AVAILABLE'
          return (
            <Card key={g.id} className={selectable ? '' : 'opacity-70'}>
              <div className="flex items-center justify-between">
                <p className="text-sm font-semibold text-neutral-900">{g.name}</p>
                <StatusPill status={g.status} />
              </div>
              <p className="mt-1 text-xs text-neutral-500">{g.phone} · {g.experience} kinh nghiệm</p>
              {selectable ? (
                <p className="mt-2 flex items-center gap-1.5 text-xs text-emerald-600">
                  <CheckCircle2 size={12} /> Còn trống lịch ngày {tour.date}
                </p>
              ) : (
                <p className="mt-2 text-xs text-amber-600">Đang được phân công cho tour khác</p>
              )}
              <Button className="mt-3 w-full" size="sm" variant={selectable ? 'dark' : 'outline'} disabled={!selectable}>
                {selectable ? 'Chọn HDV này' : 'Không khả dụng'}
              </Button>
            </Card>
          )
        })}
      </div>

      <Card className="mt-5 max-w-xl">
        <label className="block">
          <span className="mb-1.5 block text-xs font-medium text-neutral-500">Gán vào xe / nhóm</span>
          <select className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none">
            <option>Xe 30F-882.15 - Toàn bộ đoàn ({tour.students} HS)</option>
          </select>
        </label>
        <label className="mt-4 block">
          <span className="mb-1.5 block text-xs font-medium text-neutral-500">HDV dự phòng (khuyến nghị)</span>
          <input className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" placeholder="Chọn HDV dự phòng nếu có" />
        </label>
        <div className="mt-5 flex gap-2">
          <Button to={`/tour-operator/tours/${tour.id}/plan`}>Lưu phân công</Button>
          <Button to={`/tour-operator/tours/${tour.id}/plan`} variant="ghost">Huỷ</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
