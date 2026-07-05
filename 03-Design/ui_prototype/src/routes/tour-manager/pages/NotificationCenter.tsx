import { Link } from 'react-router-dom'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { notifications } from '../data'

export default function NotificationCenter() {
  return (
    <DashboardLayout roleLabel="Phạm Quang Huy" roleSubLabel="Tour Manager" navGroups={navGroups}>
      <PageHeader
        eyebrow="Tour Manager"
        title="Notification Center"
        description="Thông báo CRITICAL luôn được ưu tiên hiển thị đầu danh sách."
      />
      <Card padded={false}>
        <div className="divide-y divide-neutral-100">
          {notifications.map((n) => (
            <Link
              key={n.id}
              to={n.link}
              className={`flex items-center justify-between gap-4 px-5 py-4 hover:bg-neutral-50 ${
                n.severity === 'CRITICAL' ? 'bg-red-50/60' : ''
              }`}
            >
              <div>
                <p className={`text-sm ${n.severity === 'CRITICAL' ? 'font-semibold text-red-700' : 'text-neutral-800'}`}>
                  {n.title}
                </p>
                <p className="mt-1 text-xs text-neutral-400">{n.time}</p>
              </div>
              <StatusPill status={n.severity} />
            </Link>
          ))}
        </div>
      </Card>
    </DashboardLayout>
  )
}
