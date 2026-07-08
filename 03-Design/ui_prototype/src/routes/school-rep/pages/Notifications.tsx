import { Bell, FileText, MessageSquareText, UserPlus } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import EmptyState from '../../../shared/components/EmptyState'
import { navGroups } from '../nav'
import { notifications } from '../data'

const ICONS: Record<string, typeof FileText> = {
  PROPOSAL: FileText,
  PLAN: MessageSquareText,
  ACCOUNT: UserPlus,
}

const TONES: Record<string, string> = {
  PROPOSAL: 'text-blue-500 bg-blue-50',
  PLAN: 'text-emerald-500 bg-emerald-50',
  ACCOUNT: 'text-amber-500 bg-amber-50',
}

export default function Notifications() {
  return (
    <DashboardLayout roleLabel="Vũ Kim Ngân" roleSubLabel="School Representative" navGroups={navGroups}>
      <PageHeader eyebrow="Tài khoản" title="Notification Center" description="Cập nhật liên quan đến booking, đề xuất và kế hoạch của trường." />
      {notifications.length > 0 ? (
        <Card padded={false}>
          <div className="divide-y divide-neutral-100">
            {notifications.map((n) => {
              const Icon = ICONS[n.type] ?? Bell
              return (
                <div key={n.id} className="flex items-start gap-3 px-5 py-4">
                  <span className={`flex size-9 shrink-0 items-center justify-center rounded-full ${TONES[n.type] ?? 'text-neutral-500 bg-neutral-100'}`}>
                    <Icon size={15} />
                  </span>
                  <div>
                    <p className="text-sm text-neutral-800">{n.title}</p>
                    <p className="mt-0.5 text-xs text-neutral-400">{n.time}</p>
                  </div>
                </div>
              )
            })}
          </div>
        </Card>
      ) : (
        <EmptyState icon={Bell} title="Không có thông báo nào" description="Bạn sẽ nhận thông báo khi có cập nhật mới về booking của trường." />
      )}
    </DashboardLayout>
  )
}
