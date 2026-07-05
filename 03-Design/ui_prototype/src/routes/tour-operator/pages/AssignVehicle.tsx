import { useParams } from 'react-router-dom'
import { AlertTriangle, CheckCircle2 } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { tourInstances, vehicles } from '../data'

export default function AssignVehicle() {
  const { id } = useParams()
  const tour = tourInstances.find((t) => t.id === id) ?? tourInstances[0]

  return (
    <DashboardLayout roleLabel="Lê Văn Sơn" roleSubLabel="Tour Operator Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Tour được phân công', to: '/tour-operator/tours' },
          { label: tour.id, to: `/tour-operator/tours/${tour.id}` },
          { label: 'Kế hoạch vận hành', to: `/tour-operator/tours/${tour.id}/plan` },
          { label: 'Phân công xe' },
        ]}
        title="Phân công xe và tài xế"
        description={`Sức chứa xe phải ≥ số học sinh dự kiến (${tour.students} HS) theo BR-32.`}
      />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {vehicles.map((v) => {
          const sufficient = v.capacity >= tour.students
          const selectable = v.status === 'AVAILABLE' && sufficient
          return (
            <Card key={v.id} className={selectable ? '' : 'opacity-70'}>
              <div className="flex items-center justify-between">
                <p className="text-sm font-semibold text-neutral-900">{v.plate}</p>
                <StatusPill status={v.status} />
              </div>
              <p className="mt-1 text-xs text-neutral-500">{v.type} · {v.provider}</p>
              <p className="mt-2 text-sm text-neutral-700">Sức chứa: <span className="font-medium">{v.capacity} chỗ</span></p>
              {!sufficient && (
                <p className="mt-2 flex items-center gap-1.5 text-xs text-red-500">
                  <AlertTriangle size={12} /> Không đủ sức chứa cho {tour.students} HS
                </p>
              )}
              {sufficient && v.status === 'AVAILABLE' && (
                <p className="mt-2 flex items-center gap-1.5 text-xs text-emerald-600">
                  <CheckCircle2 size={12} /> Đủ điều kiện phân công
                </p>
              )}
              <Button className="mt-3 w-full" size="sm" variant={selectable ? 'dark' : 'outline'} disabled={!selectable}>
                {selectable ? 'Chọn xe này' : 'Không khả dụng'}
              </Button>
            </Card>
          )
        })}
      </div>

      <Card className="mt-5 max-w-xl">
        <label className="block">
          <span className="mb-1.5 block text-xs font-medium text-neutral-500">Tài xế phụ trách</span>
          <input className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" placeholder="Nguyễn Văn Bình - 097 654 3210" />
        </label>
        <label className="mt-4 block">
          <span className="mb-1.5 block text-xs font-medium text-neutral-500">Nhóm học sinh gán cho xe</span>
          <select className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none">
            <option>Toàn bộ đoàn ({tour.students} HS)</option>
            <option>Nhóm 1 - Lớp 5A1</option>
            <option>Nhóm 2 - Lớp 5A2</option>
          </select>
        </label>
        <div className="mt-5 flex gap-2">
          <Button to={`/tour-operator/tours/${tour.id}/plan`}>Lưu phân công</Button>
          <Button to={`/tour-operator/tours/${tour.id}/plan`} variant="ghost">Huỷ</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
