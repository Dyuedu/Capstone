import { useParams } from 'react-router-dom'
import { CheckCircle2, Circle, Image as ImageIcon } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import EmptyState from '../../../shared/components/EmptyState'
import { navGroups } from '../nav'
import { operationReports, incidents } from '../data'

export default function OperationReport() {
  const { id } = useParams()
  const report = id ? operationReports[id] : undefined

  return (
    <DashboardLayout roleLabel="Phạm Quang Huy" roleSubLabel="Tour Manager" navGroups={navGroups}>
      <PageHeader
        eyebrow="Tour Manager"
        title="Operation Report"
        description={report ? `Tour ${report.tourInstanceId} · Xuất báo cáo lúc ${report.generatedAt}` : 'Chưa có báo cáo cho tour này'}
      />

      {!report ? (
        <EmptyState
          icon={ImageIcon}
          title="Chưa có báo cáo vận hành"
          description="Báo cáo chỉ được tạo sau khi tour chuyển trạng thái COMPLETED và mọi phiên điểm danh đã đóng (BR-105)."
        />
      ) : (
        <div className="grid gap-6 lg:grid-cols-[1.4fr_1fr]">
          <div className="space-y-6">
            <Card>
              <p className="text-sm font-semibold text-neutral-900">Điểm danh theo checkpoint</p>
              <div className="mt-4 space-y-2">
                {report.attendance.map((a) => (
                  <div key={a.checkpoint} className="flex items-center justify-between rounded-lg bg-neutral-50 px-3.5 py-2.5 text-sm">
                    <span className="text-neutral-700">{a.checkpoint}</span>
                    <span className="font-medium text-neutral-900">{a.present}/{a.total}</span>
                  </div>
                ))}
              </div>
            </Card>

            <Card>
              <p className="text-sm font-semibold text-neutral-900">Sự cố trong chuyến đi</p>
              <div className="mt-4 space-y-2">
                {report.incidentIds.length === 0 && <p className="text-sm text-neutral-400">Không ghi nhận sự cố nào.</p>}
                {report.incidentIds.map((incId) => {
                  const inc = incidents.find((i) => i.id === incId)
                  if (!inc) return null
                  return (
                    <div key={incId} className="flex items-center justify-between rounded-lg bg-neutral-50 px-3.5 py-2.5 text-sm">
                      <span className="text-neutral-700">{inc.id} · {inc.type.replaceAll('_', ' ')}</span>
                      <span className="text-xs text-neutral-400">{inc.time}</span>
                    </div>
                  )
                })}
              </div>
            </Card>

            <Card>
              <p className="text-sm font-semibold text-neutral-900">Tổng hợp thiết bị định vị</p>
              <div className="mt-4 space-y-2">
                {report.trackerSummary.map((t) => (
                  <div key={t.deviceCode} className="rounded-lg bg-neutral-50 px-3.5 py-2.5 text-sm">
                    <p className="font-medium text-neutral-800">{t.deviceCode} · {t.target}</p>
                    <p className="mt-0.5 text-xs text-neutral-500">{t.note}</p>
                  </div>
                ))}
              </div>
            </Card>
          </div>

          <div className="space-y-6">
            <Card>
              <p className="text-sm font-semibold text-neutral-900">Kết quả checklist</p>
              <div className="mt-4 space-y-2.5">
                {report.checklistResults.map((c) => (
                  <div key={c.label} className="flex items-start gap-2 text-sm">
                    {c.done ? (
                      <CheckCircle2 size={16} className="mt-0.5 shrink-0 text-emerald-500" />
                    ) : (
                      <Circle size={16} className="mt-0.5 shrink-0 text-neutral-300" />
                    )}
                    <span className={c.done ? 'text-neutral-700' : 'text-neutral-400'}>{c.label}</span>
                  </div>
                ))}
              </div>
            </Card>
            <Card>
              <p className="flex items-center gap-2 text-sm font-semibold text-neutral-900">
                <ImageIcon size={15} /> Media đã duyệt
              </p>
              <p className="mt-3 text-2xl font-semibold text-neutral-950">{report.mediaCount}</p>
              <p className="mt-1 text-xs text-neutral-400">ảnh/video đã hiển thị cho phụ huynh</p>
            </Card>
          </div>
        </div>
      )}
    </DashboardLayout>
  )
}
