import { useParams } from 'react-router-dom'
import { AlertTriangle, CheckCircle2, Lock } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { tourInstances, getPlanSteps } from '../data'

export default function LockPlan() {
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
          { label: 'Khoá kế hoạch' },
        ]}
        title="Khoá Kế hoạch Vận hành"
        description={`${tour.tour} · ${tour.school} · Khởi hành ${tour.date}`}
      />

      <Card className="max-w-2xl">
        <p className="mb-3 text-sm font-semibold text-neutral-900">Kiểm tra lần cuối trước khi khoá</p>
        <div className="space-y-2">
          {steps.map((s) => (
            <div key={s.key} className="flex items-center gap-2.5 rounded-lg bg-neutral-50 px-3 py-2.5 text-sm">
              <CheckCircle2 size={15} className="shrink-0 text-emerald-500" />
              <span className="text-neutral-700">{s.label}</span>
            </div>
          ))}
        </div>

        <div className="mt-5 flex items-start gap-2.5 rounded-lg bg-amber-50 p-4 text-xs text-amber-800">
          <AlertTriangle size={16} className="mt-0.5 shrink-0" />
          <p>
            Sau khi khoá, mọi thay đổi (đổi xe, đổi hướng dẫn viên, cập nhật lịch trình) đều cần Tour Manager
            phê duyệt lại (BR-36). Đảm bảo trường đã xác nhận số học sinh cuối cùng (BR-55) trước khi khoá.
          </p>
        </div>

        <div className="mt-5 flex gap-2">
          <Button to={`/tour-operator/tours/${tour.id}/live`} icon={<Lock size={14} />}>
            Khoá kế hoạch
          </Button>
          <Button to={`/tour-operator/tours/${tour.id}/plan`} variant="ghost">Quay lại</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
