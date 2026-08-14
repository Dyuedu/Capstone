import { useParams } from 'react-router-dom'
import { QrCode } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { tourInstances, trackers } from '../data'

export default function AssignVehicleTracker() {
  const { id } = useParams()
  const tour = tourInstances.find((t) => t.id === id) ?? tourInstances[0]
  const available = trackers.filter((t) => t.status === 'AVAILABLE')

  return (
    <DashboardLayout roleLabel="Lê Văn Sơn" roleSubLabel="Tour Operator Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Tour được phân công', to: '/tour-operator/tours' },
          { label: tour.id, to: `/tour-operator/tours/${tour.id}` },
          { label: 'Kế hoạch vận hành', to: `/tour-operator/tours/${tour.id}/plan` },
          { label: 'Gán tracker xe' },
        ]}
        title="Gán tracker GPS cho xe"
        description="Mỗi thiết bị chỉ được gán cho một mục tiêu duy nhất (BR-34, BR-35)."
      />

      <Card className="mb-5 max-w-xl">
        <p className="mb-2 text-xs font-medium text-neutral-500">Quét mã QR hoặc nhập mã thiết bị</p>
        <div className="flex items-center gap-2">
          <div className="flex flex-1 items-center gap-2 rounded-xl border border-neutral-200 px-4 py-2.5">
            <QrCode size={16} className="text-neutral-400" />
            <input className="w-full bg-transparent text-sm outline-none placeholder:text-neutral-400" placeholder="VD: VTK-A031" />
          </div>
          <Button size="sm">Xác nhận mã</Button>
        </div>
      </Card>

      <p className="mb-3 text-xs font-medium uppercase tracking-wide text-neutral-400">Thiết bị đang AVAILABLE</p>
      <Card padded={false}>
        <div className="divide-y divide-neutral-100">
          {available.map((t) => (
            <div key={t.id} className="flex items-center justify-between px-5 py-4">
              <div>
                <p className="text-sm font-medium text-neutral-900">{t.deviceCode}</p>
                <p className="text-xs text-neutral-400">{t.id} · Pin {t.battery}%</p>
              </div>
              <div className="flex items-center gap-3">
                <StatusPill status={t.status} />
                <Button size="sm">Gán cho xe</Button>
              </div>
            </div>
          ))}
          {available.length === 0 && (
            <p className="px-5 py-6 text-center text-sm text-neutral-400">Không còn thiết bị AVAILABLE.</p>
          )}
        </div>
      </Card>

      <div className="mt-5 flex gap-2">
        <Button to={`/tour-operator/tours/${tour.id}/plan`}>Lưu và quay lại kế hoạch</Button>
        <Button to={`/tour-operator/tours/${tour.id}/plan`} variant="ghost">Huỷ</Button>
      </div>
    </DashboardLayout>
  )
}
