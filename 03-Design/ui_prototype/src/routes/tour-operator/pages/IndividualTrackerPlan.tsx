import { useParams } from 'react-router-dom'
import { ShieldAlert, ShieldCheck } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { tourInstances, highSupervisionStudents, trackers } from '../data'

export default function IndividualTrackerPlan() {
  const { id } = useParams()
  const tour = tourInstances.find((t) => t.id === id) ?? tourInstances[0]
  const availableTrackers = trackers.filter((t) => t.status === 'AVAILABLE')

  return (
    <DashboardLayout roleLabel="Lê Văn Sơn" roleSubLabel="Tour Operator Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Tour được phân công', to: '/tour-operator/tours' },
          { label: tour.id, to: `/tour-operator/tours/${tour.id}` },
          { label: 'Kế hoạch vận hành', to: `/tour-operator/tours/${tour.id}/plan` },
          { label: 'Tracker cá nhân' },
        ]}
        title="Lập kế hoạch tracker cá nhân"
        description="Chỉ áp dụng cho học sinh cần giám sát cao, phải có authorization record hợp lệ (BR-28)."
        actions={<StatusPill status="PENDING_REVIEW" label="Chờ Tour Manager duyệt" />}
      />

      <Card padded={false}>
        <div className="divide-y divide-neutral-100">
          {highSupervisionStudents.map((s) => (
            <div key={s.id} className="flex items-center justify-between gap-4 px-5 py-4">
              <div className="flex items-start gap-3">
                {s.authorized ? (
                  <ShieldCheck size={18} className="mt-0.5 shrink-0 text-emerald-500" />
                ) : (
                  <ShieldAlert size={18} className="mt-0.5 shrink-0 text-amber-500" />
                )}
                <div>
                  <p className="text-sm font-medium text-neutral-900">{s.name} · Lớp {s.class}</p>
                  <p className="mt-0.5 text-xs text-neutral-400">{s.reason}</p>
                  {!s.authorized && (
                    <p className="mt-1 text-xs text-amber-600">Chưa có authorization record — cần phụ huynh/nhà trường xác nhận trước khi gán.</p>
                  )}
                </div>
              </div>
              <div className="flex items-center gap-2">
                <select disabled={!s.authorized} className="rounded-xl border border-neutral-200 px-3 py-2 text-xs outline-none disabled:bg-neutral-50 disabled:text-neutral-400">
                  <option>Chọn tracker</option>
                  {availableTrackers.map((t) => (
                    <option key={t.id}>{t.deviceCode}</option>
                  ))}
                </select>
                <Button size="sm" disabled={!s.authorized}>Gán</Button>
              </div>
            </div>
          ))}
        </div>
      </Card>

      <Card className="mt-4 bg-amber-50/60">
        <p className="text-xs text-amber-700">
          Danh sách tracker cá nhân sẽ được gửi kèm kế hoạch và chờ Tour Manager duyệt trước khi có hiệu lực.
        </p>
      </Card>

      <div className="mt-5 flex gap-2">
        <Button to={`/tour-operator/tours/${tour.id}/plan`}>Lưu và quay lại kế hoạch</Button>
        <Button to={`/tour-operator/tours/${tour.id}/plan`} variant="ghost">Huỷ</Button>
      </div>
    </DashboardLayout>
  )
}
