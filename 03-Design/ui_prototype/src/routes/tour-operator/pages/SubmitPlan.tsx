import { useParams } from 'react-router-dom'
import { CheckCircle2, Send } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { tourInstances, getPlanSteps, emergencyContacts } from '../data'

export default function SubmitPlan() {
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
          { label: 'Gửi duyệt' },
        ]}
        title="Gửi kế hoạch cho Tour Manager duyệt"
        description={`${tour.tour} · ${tour.school} · ${tour.students} học sinh`}
      />

      <Card className="max-w-2xl">
        <p className="mb-3 text-sm font-semibold text-neutral-900">Tóm tắt thành phần kế hoạch</p>
        <div className="space-y-2">
          {steps.map((s) => (
            <div key={s.key} className="flex items-center justify-between rounded-lg bg-neutral-50 px-3 py-2.5 text-sm">
              <span className="text-neutral-700">{s.label}</span>
              <span className={`flex items-center gap-1.5 text-xs font-medium ${s.done ? 'text-emerald-600' : 'text-amber-600'}`}>
                <CheckCircle2 size={13} /> {s.done ? 'Hoàn thành' : 'Chưa hoàn thành'}
              </span>
            </div>
          ))}
          <div className="flex items-center justify-between rounded-lg bg-neutral-50 px-3 py-2.5 text-sm">
            <span className="text-neutral-700">Liên hệ khẩn cấp</span>
            <span className="text-xs font-medium text-emerald-600">{emergencyContacts.length} liên hệ đã thiết lập</span>
          </div>
        </div>

        <p className="mt-4 flex items-start gap-2 text-xs text-neutral-500">
          <CheckCircle2 size={14} className="mt-0.5 shrink-0 text-emerald-500" />
          Kế hoạch phải đầy đủ itinerary, xe, hướng dẫn viên, danh sách điểm danh và liên hệ khẩn cấp (BR-31) trước khi gửi.
          Tour Manager phải duyệt kế hoạch trước khi hoàn tất bước này (BR-37).
        </p>

        <div className="mt-5 flex gap-2">
          <Button to={`/tour-operator/tours/${tour.id}/plan`} icon={<Send size={14} />}>
            Gửi duyệt
          </Button>
          <Button to={`/tour-operator/tours/${tour.id}/plan`} variant="ghost">Quay lại</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
