import { AlertTriangle, FileCheck2, ListChecks, Radio } from 'lucide-react'
import { Link } from 'react-router-dom'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import StatCard from '../../../shared/components/StatCard'
import Card from '../../../shared/components/Card'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { contracts, operationPlans, tourInstances, incidents } from '../data'

export default function Dashboard() {
  const pendingContracts = contracts.filter((c) => c.status === 'CONTRACT_UPLOADED')
  const pendingPlans = operationPlans.filter((p) => p.status === 'SUBMITTED')
  const liveTours = tourInstances.filter((t) => t.status === 'LIVE')
  const openIncidents = incidents.filter((i) => i.status !== 'RESOLVED')

  return (
    <DashboardLayout roleLabel="Phạm Quang Huy" roleSubLabel="Tour Manager" navGroups={navGroups}>
      <PageHeader
        eyebrow="Tour Manager"
        title="Xin chào, Huy 👋"
        description="Tổng quan hệ thống: tour đang vận hành, hợp đồng và kế hoạch chờ duyệt, sự cố cần theo dõi."
      />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard icon={Radio} label="Tour đang active" value={String(liveTours.length)} hint="Đang giám sát live" tone="success" />
        <StatCard icon={FileCheck2} label="Hợp đồng chờ duyệt" value={String(pendingContracts.length)} hint="Cần xem xét trong 24h" tone="warning" />
        <StatCard icon={ListChecks} label="Kế hoạch chờ duyệt" value={String(pendingPlans.length)} hint="Từ Tour Operator Staff" />
        <StatCard icon={AlertTriangle} label="Sự cố cần theo dõi" value={String(openIncidents.length)} hint="Chưa resolved" tone="danger" />
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-[1.4fr_1fr]">
        <Card padded={false}>
          <div className="flex items-center justify-between border-b border-neutral-100 p-5">
            <p className="text-sm font-semibold text-neutral-900">Hợp đồng chờ duyệt</p>
            <Link to="/tour-manager/contracts" className="text-xs font-medium text-neutral-500 hover:text-neutral-950">
              Xem tất cả
            </Link>
          </div>
          <div className="divide-y divide-neutral-100">
            {pendingContracts.length === 0 && (
              <p className="px-5 py-6 text-sm text-neutral-400">Không có hợp đồng nào đang chờ duyệt.</p>
            )}
            {pendingContracts.map((c) => (
              <Link key={c.id} to={`/tour-manager/contracts/${c.id}`} className="flex items-center justify-between px-5 py-4 hover:bg-neutral-50">
                <div>
                  <p className="text-sm font-medium text-neutral-900">{c.school}</p>
                  <p className="mt-0.5 text-xs text-neutral-400">{c.id} · {c.tour} · {c.students} HS</p>
                </div>
                <StatusPill status={c.status} />
              </Link>
            ))}
          </div>
        </Card>

        <Card>
          <p className="text-sm font-semibold text-neutral-900">Sự cố gần đây</p>
          <div className="mt-4 space-y-3 text-sm">
            {incidents.slice(0, 3).map((inc) => (
              <Link
                key={inc.id}
                to={`/tour-manager/incidents/${inc.id}`}
                className="flex items-center justify-between rounded-lg bg-neutral-50 px-3 py-2.5 hover:bg-neutral-100"
              >
                <span className="text-neutral-700">{inc.location}</span>
                <StatusPill status={inc.severity} />
              </Link>
            ))}
          </div>
        </Card>
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-[1.4fr_1fr]">
        <Card padded={false}>
          <div className="flex items-center justify-between border-b border-neutral-100 p-5">
            <p className="text-sm font-semibold text-neutral-900">Kế hoạch vận hành chờ duyệt</p>
            <Link to="/tour-manager/plans" className="text-xs font-medium text-neutral-500 hover:text-neutral-950">
              Xem tất cả
            </Link>
          </div>
          <div className="divide-y divide-neutral-100">
            {pendingPlans.map((p) => (
              <Link key={p.id} to={`/tour-manager/plans/${p.id}`} className="flex items-center justify-between px-5 py-4 hover:bg-neutral-50">
                <div>
                  <p className="text-sm font-medium text-neutral-900">{p.tour}</p>
                  <p className="mt-0.5 text-xs text-neutral-400">{p.id} · {p.school} · nộp bởi {p.submittedBy}</p>
                </div>
                <StatusPill status={p.status} />
              </Link>
            ))}
          </div>
        </Card>

        <Card>
          <p className="text-sm font-semibold text-neutral-900">Tour đang LIVE</p>
          <div className="mt-4 space-y-3 text-sm">
            {liveTours.map((t) => (
              <Link key={t.id} to="/tour-manager/live" className="flex items-center justify-between rounded-lg bg-neutral-50 px-3 py-2.5 hover:bg-neutral-100">
                <span className="text-neutral-700">{t.school}</span>
                <span className="text-xs text-neutral-400">{t.date}</span>
              </Link>
            ))}
            {liveTours.length === 0 && <p className="text-xs text-neutral-400">Không có tour nào đang live.</p>}
          </div>
        </Card>
      </div>
    </DashboardLayout>
  )
}
