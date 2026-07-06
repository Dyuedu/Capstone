import { useParams } from 'react-router-dom'
import { MessageSquareWarning } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { tourInstances, revisionNotes, getPlanSteps } from '../data'

export default function UpdatePlan() {
  const { id } = useParams()
  const tour = tourInstances.find((t) => t.id === id) ?? tourInstances[0]
  const steps = getPlanSteps(tour.id)

  return (
    <DashboardLayout roleLabel="Lê Văn Sơn" roleSubLabel="Tour Operator Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Tour được phân công', to: '/tour-operator/tours' },
          { label: tour.id, to: `/tour-operator/tours/${tour.id}` },
          { label: 'Kế hoạch vận hành', to: `/tour-operator/tours/${tour.id}/plan` },
          { label: 'Cập nhật kế hoạch' },
        ]}
        title="Cập nhật kế hoạch vận hành"
        description={`${tour.tour} · ${tour.school}`}
        actions={<StatusPill status="REVISION_REQUESTED" />}
      />

      <Card className="mb-5 max-w-2xl border-amber-200 bg-amber-50/60">
        {revisionNotes.map((r) => (
          <div key={r.id} className="flex items-start gap-3">
            <MessageSquareWarning size={18} className="mt-0.5 shrink-0 text-amber-600" />
            <div>
              <p className="text-sm font-medium text-neutral-900">Ghi chú từ {r.from}</p>
              <p className="mt-1 text-sm text-neutral-700">{r.note}</p>
              <p className="mt-1.5 text-xs text-neutral-400">{r.time}</p>
            </div>
          </div>
        ))}
      </Card>

      <Card className="max-w-2xl">
        <p className="mb-3 text-sm font-semibold text-neutral-900">Chỉnh sửa thành phần kế hoạch</p>
        <div className="space-y-2">
          {steps.map((s) => (
            <div key={s.key} className="flex items-center justify-between rounded-lg bg-neutral-50 px-3 py-2.5 text-sm">
              <span className="text-neutral-700">{s.label}</span>
              <Button to={s.path} variant="outline" size="sm">Chỉnh sửa</Button>
            </div>
          ))}
        </div>
        <div className="mt-5 flex gap-2">
          <Button to={`/tour-operator/tours/${tour.id}/plan/submit`}>Gửi lại duyệt</Button>
          <Button to={`/tour-operator/tours/${tour.id}/plan`} variant="ghost">Quay lại kế hoạch</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
