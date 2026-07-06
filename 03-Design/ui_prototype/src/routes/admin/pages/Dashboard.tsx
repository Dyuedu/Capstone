import { AlertTriangle, MapPinned, ScrollText, ShieldAlert, Trash2, Users } from 'lucide-react'
import { Link } from 'react-router-dom'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import StatCard from '../../../shared/components/StatCard'
import Card from '../../../shared/components/Card'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { accounts, allAuditLogs, erasureRequests } from '../data'

const ALERTS = [
  {
    id: 'ALT-01',
    icon: ShieldAlert,
    tone: 'text-red-500 bg-red-50',
    title: 'Tài khoản Hoàng Bảo Châu bị tạm khoá do đăng nhập bất thường',
    time: '25 phút trước',
  },
  {
    id: 'ALT-02',
    icon: MapPinned,
    tone: 'text-amber-600 bg-amber-50',
    title: 'Tour TI-1802 mất tín hiệu định vị xe hơn 5 phút',
    time: '1 giờ trước',
  },
  {
    id: 'ALT-03',
    icon: Trash2,
    tone: 'text-blue-500 bg-blue-50',
    title: 'Có yêu cầu xoá dữ liệu phụ huynh mới cần xử lý',
    time: '3 giờ trước',
  },
]

export default function Dashboard() {
  const pendingErasure = erasureRequests.filter((r) => r.status === 'PENDING').length
  const activeAccounts = accounts.filter((a) => a.status === 'ACTIVE').length
  const todayLogs = allAuditLogs.filter((l) => l.time.startsWith('01/07/2026') || l.time.startsWith('30/06/2026'))

  return (
    <DashboardLayout roleLabel="Admin System" roleSubLabel="Administrator" navGroups={navGroups}>
      <PageHeader
        eyebrow="Administrator"
        title="Tổng quan hệ thống"
        description="Theo dõi tình trạng tài khoản, hoạt động tour, và các cảnh báo cần Admin xử lý."
      />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard icon={Users} label="Tổng tài khoản" value={String(accounts.length)} hint={`${activeAccounts} đang hoạt động`} />
        <StatCard icon={MapPinned} label="Tour đang hoạt động" value="4" hint="Đang di chuyển hoặc tại điểm đến" tone="success" />
        <StatCard
          icon={Trash2}
          label="Yêu cầu xoá dữ liệu"
          value={String(pendingErasure)}
          hint="Đang chờ Admin duyệt"
          tone={pendingErasure > 0 ? 'warning' : 'neutral'}
        />
        <StatCard icon={ScrollText} label="Sự kiện audit hôm nay" value={String(todayLogs.length)} hint="Ghi nhận trong 24h qua" />
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-[1.4fr_1fr]">
        <Card padded={false}>
          <div className="flex items-center justify-between border-b border-neutral-100 p-5">
            <p className="text-sm font-semibold text-neutral-900">Hoạt động audit gần đây</p>
            <Link to="/admin/audit-logs" className="text-xs font-medium text-neutral-500 hover:text-neutral-950">
              Xem tất cả
            </Link>
          </div>
          <div className="divide-y divide-neutral-100">
            {allAuditLogs.slice(0, 5).map((log) => (
              <div key={log.id} className="flex items-center justify-between px-5 py-3.5">
                <div>
                  <p className="text-sm font-medium text-neutral-900">{log.actor}</p>
                  <p className="mt-0.5 text-xs text-neutral-400">
                    {log.action} · {log.entity}
                  </p>
                </div>
                <span className="text-xs text-neutral-400">{log.time}</span>
              </div>
            ))}
          </div>
        </Card>

        <Card padded={false}>
          <div className="flex items-center gap-2 border-b border-neutral-100 p-5">
            <AlertTriangle size={15} className="text-amber-500" />
            <p className="text-sm font-semibold text-neutral-900">Cảnh báo hệ thống</p>
          </div>
          <div className="divide-y divide-neutral-100">
            {ALERTS.map((a) => (
              <div key={a.id} className="flex items-start gap-3 px-5 py-4">
                <span className={`flex size-9 shrink-0 items-center justify-center rounded-full ${a.tone}`}>
                  <a.icon size={15} />
                </span>
                <div>
                  <p className="text-sm text-neutral-800">{a.title}</p>
                  <p className="mt-0.5 text-xs text-neutral-400">{a.time}</p>
                </div>
              </div>
            ))}
          </div>
        </Card>
      </div>

      <Card className="mt-6" padded={false}>
        <div className="flex items-center justify-between border-b border-neutral-100 p-5">
          <p className="text-sm font-semibold text-neutral-900">Tài khoản mới thay đổi trạng thái</p>
          <Link to="/admin/accounts" className="text-xs font-medium text-neutral-500 hover:text-neutral-950">
            Quản lý tài khoản
          </Link>
        </div>
        <div className="divide-y divide-neutral-100">
          {accounts.slice(0, 4).map((acc) => (
            <Link
              key={acc.id}
              to={`/admin/accounts/${acc.id}`}
              className="flex items-center justify-between px-5 py-3.5 hover:bg-neutral-50"
            >
              <div>
                <p className="text-sm font-medium text-neutral-900">{acc.name}</p>
                <p className="mt-0.5 text-xs text-neutral-400">{acc.email} · {acc.role.replaceAll('_', ' ')}</p>
              </div>
              <StatusPill status={acc.status} />
            </Link>
          ))}
        </div>
      </Card>
    </DashboardLayout>
  )
}
