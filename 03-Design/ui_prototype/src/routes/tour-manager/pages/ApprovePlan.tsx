import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { CheckCircle2, Circle, RotateCcw } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { operationPlans } from '../data'

export default function ApprovePlan() {
  const { id } = useParams()
  const navigate = useNavigate()
  const plan = operationPlans.find((p) => p.id === id) ?? operationPlans[0]
  const [returning, setReturning] = useState(false)
  const [notes, setNotes] = useState('')

  return (
    <DashboardLayout roleLabel="Phạm Quang Huy" roleSubLabel="Tour Manager" navGroups={navGroups}>
      <PageHeader
        crumbs={[{ label: 'Operation Plan Review', to: '/tour-manager/plans' }, { label: plan.id }]}
        title={plan.tour}
        description={`${plan.school} · ${plan.students} học sinh · nộp bởi ${plan.submittedBy} lúc ${plan.submittedAt}`}
        actions={<StatusPill status={plan.status} />}
      />

      <div className="grid gap-6 lg:grid-cols-[1.4fr_1fr]">
        <div className="space-y-4">
          <Card>
            <p className="text-sm font-semibold text-neutral-900">Lịch trình</p>
            <div className="mt-3 space-y-2.5">
              {plan.itinerary.map((it, i) => (
                <div key={i} className="flex gap-3 text-sm">
                  <span className="w-28 shrink-0 font-medium text-neutral-500">{it.time}</span>
                  <span className="text-neutral-700">{it.item}</span>
                </div>
              ))}
            </div>
          </Card>

          <Card>
            <p className="text-sm font-semibold text-neutral-900">Nguồn lực</p>
            <dl className="mt-3 grid gap-3 text-sm sm:grid-cols-1">
              <div><dt className="text-xs text-neutral-400">Phương tiện</dt><dd className="mt-0.5 font-medium text-neutral-800">{plan.vehicle}</dd></div>
              <div><dt className="text-xs text-neutral-400">Hướng dẫn viên</dt><dd className="mt-0.5 font-medium text-neutral-800">{plan.guide}</dd></div>
              <div><dt className="text-xs text-neutral-400">Thiết bị định vị</dt><dd className="mt-0.5 font-medium text-neutral-800">{plan.tracker}</dd></div>
            </dl>
          </Card>

          <Card>
            <p className="text-sm font-semibold text-neutral-900">Checklist chuẩn bị</p>
            <div className="mt-3 space-y-2">
              {plan.checklist.map((c) => (
                <div key={c.label} className="flex items-center gap-2.5 text-sm">
                  {c.done ? (
                    <CheckCircle2 size={16} className="shrink-0 text-emerald-500" />
                  ) : (
                    <Circle size={16} className="shrink-0 text-neutral-300" />
                  )}
                  <span className={c.done ? 'text-neutral-700' : 'text-neutral-400'}>{c.label}</span>
                </div>
              ))}
            </div>
          </Card>
        </div>

        <div className="space-y-4">
          {!returning ? (
            <Card>
              <p className="text-sm font-semibold text-neutral-900">Quyết định</p>
              <p className="mt-2 text-xs text-neutral-400">
                TM phải duyệt kế hoạch trước khi hệ thống khóa (lock) để triển khai (BR-37).
              </p>
              <div className="mt-4 flex flex-col gap-2">
                <Button onClick={() => navigate('/tour-manager/live')}>Approve kế hoạch</Button>
                <Button variant="outline" icon={<RotateCcw size={14} />} onClick={() => setReturning(true)}>
                  Trả lại để chỉnh sửa
                </Button>
              </div>
            </Card>
          ) : (
            <Card>
              <p className="text-sm font-semibold text-amber-600">Trả lại kế hoạch để chỉnh sửa</p>
              <label className="mt-3 block">
                <span className="mb-1.5 block text-xs font-medium text-neutral-500">Ghi chú cho Tour Operator Staff</span>
                <textarea
                  rows={4}
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none"
                  placeholder="Ví dụ: chưa test tín hiệu thiết bị định vị, cần cập nhật lại trước khi trình duyệt."
                />
              </label>
              <div className="mt-4 flex gap-2">
                <Button variant="danger" onClick={() => navigate('/tour-manager/plans')}>
                  Gửi trả kế hoạch (REVISION_REQUESTED)
                </Button>
                <Button variant="ghost" onClick={() => setReturning(false)}>Huỷ</Button>
              </div>
            </Card>
          )}
        </div>
      </div>
    </DashboardLayout>
  )
}
