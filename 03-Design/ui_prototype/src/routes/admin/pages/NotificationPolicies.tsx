import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { notificationPolicies } from '../data'

export default function NotificationPolicies() {
  return (
    <DashboardLayout roleLabel="Admin System" roleSubLabel="Administrator" navGroups={navGroups}>
      <PageHeader
        eyebrow="Administrator"
        title="Notification Policies"
        description="Cấu hình ưu tiên và kênh gửi thông báo theo loại sự kiện. CRITICAL luôn dùng push + kênh dự phòng (BR-53)."
      />
      <div className="space-y-4">
        {notificationPolicies.map((p) => (
          <Card key={p.id}>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-sm font-medium text-neutral-900">{p.eventType}</p>
                <div className="mt-1.5 flex items-center gap-2">
                  <StatusPill status={p.priority} />
                  <span className="text-xs text-neutral-400">Retry tối đa {p.retryLimit} lần · Escalate sau {p.escalationMinutes} phút</span>
                </div>
              </div>
              <div className="flex gap-4 text-xs text-neutral-600">
                <label className="flex items-center gap-1.5">
                  <input type="checkbox" defaultChecked={p.channels.push} className="size-3.5 rounded border-neutral-300" /> Push
                </label>
                <label className="flex items-center gap-1.5">
                  <input type="checkbox" defaultChecked={p.channels.email} className="size-3.5 rounded border-neutral-300" /> Email
                </label>
                <label className="flex items-center gap-1.5">
                  <input type="checkbox" defaultChecked={p.channels.sms} className="size-3.5 rounded border-neutral-300" /> SMS
                </label>
              </div>
            </div>
          </Card>
        ))}
      </div>
      <Button className="mt-5">Lưu cấu hình</Button>
    </DashboardLayout>
  )
}
