import { Link, useParams } from 'react-router-dom'
import { CheckCircle2, Circle, Send } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { tourInstances, getPlanSteps } from '../data'

export default function OperationPlanHub() {
  const { id } = useParams()
  const tour = tourInstances.find((t) => t.id === id) ?? tourInstances[0]
  const steps = getPlanSteps(tour.id)
  const allDone = steps.every((s) => s.done)

  return (
    <DashboardLayout roleLabel="Lê Văn Sơn" roleSubLabel="Tour Operator Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Tour được phân công', to: '/tour-operator/tours' },
          { label: tour.id, to: `/tour-operator/tours/${tour.id}` },
          { label: 'Kế hoạch vận hành' },
        ]}
        title="Kế hoạch vận hành"
        description={`${tour.tour} · ${tour.school} · Khởi hành ${tour.date}`}
        actions={<StatusPill status="DRAFT" />}
      />

      <Card className="mb-4 bg-neutral-50">
        <p className="text-xs text-neutral-500">
          Kế hoạch phải có đủ: lịch trình, xe, hướng dẫn viên, danh sách điểm danh và liên hệ khẩn cấp trước khi gửi duyệt (BR-31).
          Kế hoạch chỉ được tạo cho tour ở trạng thái CONFIRMED (BR-30).
        </p>
      </Card>

      <Card padded={false}>
        <div className="divide-y divide-neutral-100">
          {steps.map((step) => (
            <Link
              key={step.key}
              to={step.path}
              className="flex items-center justify-between px-5 py-4 hover:bg-neutral-50"
            >
              <div className="flex items-center gap-3">
                {step.done ? (
                  <CheckCircle2 size={18} className="shrink-0 text-emerald-500" />
                ) : (
                  <Circle size={18} className="shrink-0 text-neutral-300" />
                )}
                <div>
                  <p className="text-sm font-medium text-neutral-900">{step.label}</p>
                  <p className="text-xs text-neutral-400">{step.description}</p>
                </div>
              </div>
              <span className="text-xs font-medium text-neutral-500">{step.done ? 'Đã hoàn thành' : 'Chưa hoàn thành'}</span>
            </Link>
          ))}
        </div>
      </Card>

      <div className="mt-5 flex items-center justify-between rounded-xl border border-neutral-200 bg-white p-4">
        <p className="text-xs text-neutral-500">
          {allDone ? 'Tất cả thành phần đã sẵn sàng. Bạn có thể gửi kế hoạch để Tour Manager duyệt.' : 'Hoàn thiện tất cả thành phần trước khi gửi duyệt.'}
        </p>
        <Button to={`/tour-operator/tours/${tour.id}/plan/submit`} icon={<Send size={14} />}>
          Gửi duyệt
        </Button>
      </div>
    </DashboardLayout>
  )
}
