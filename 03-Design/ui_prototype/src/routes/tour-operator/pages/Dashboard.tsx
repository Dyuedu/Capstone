import { Link } from 'react-router-dom'
import { AlertTriangle, CheckCircle2, ClipboardList, MapPinned } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import StatCard from '../../../shared/components/StatCard'
import Card from '../../../shared/components/Card'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { tourInstances } from '../data'

export default function Dashboard() {
  const myTours = tourInstances.filter((t) => t.operator === 'Lê Văn Sơn')
  const pendingPlan = myTours.filter((t) => t.status === 'CONFIRMED' || t.status === 'READY')

  return (
    <DashboardLayout roleLabel="Lê Văn Sơn" roleSubLabel="Tour Operator Staff" navGroups={navGroups}>
      <PageHeader
        eyebrow="Tour Operator Staff"
        title="Xin chào, Sơn 👋"
        description="Tổng quan tour được phân công và các đầu việc lập kế hoạch đang chờ xử lý."
      />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard icon={MapPinned} label="Tour được phân công" value={String(myTours.length)} hint="Đang theo dõi" />
        <StatCard icon={ClipboardList} label="Cần lập/hoàn thiện kế hoạch" value={String(pendingPlan.length)} tone="warning" hint="Tour đã CONFIRMED" />
        <StatCard icon={CheckCircle2} label="Kế hoạch đã khoá" value="1" tone="success" hint="Sẵn sàng khởi hành" />
        <StatCard icon={AlertTriangle} label="Media chờ duyệt" value="1" tone="danger" hint="Cần xử lý trong hôm nay" />
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-[1.6fr_1fr]">
        <Card padded={false}>
          <div className="flex items-center justify-between border-b border-neutral-100 p-5">
            <p className="text-sm font-semibold text-neutral-900">Tour được phân công cho bạn</p>
            <Link to="/tour-operator/tours" className="text-xs font-medium text-neutral-500 hover:text-neutral-950">
              Xem tất cả
            </Link>
          </div>
          <div className="divide-y divide-neutral-100">
            {myTours.map((t) => (
              <Link key={t.id} to={`/tour-operator/tours/${t.id}`} className="flex items-center justify-between px-5 py-4 hover:bg-neutral-50">
                <div>
                  <p className="text-sm font-medium text-neutral-900">{t.tour}</p>
                  <p className="mt-0.5 text-xs text-neutral-400">{t.id} · {t.school} · {t.students} HS · {t.date}</p>
                </div>
                <StatusPill status={t.status} />
              </Link>
            ))}
          </div>
        </Card>

        <Card>
          <p className="text-sm font-semibold text-neutral-900">Việc cần làm</p>
          <div className="mt-4 space-y-3 text-sm">
            <Link to="/tour-operator/tours/TI-1801/plan" className="flex items-center justify-between rounded-lg bg-neutral-50 px-3 py-2.5 hover:bg-neutral-100">
              <span className="text-neutral-700">Hoàn thiện kế hoạch vận hành TI-1801</span>
              <span className="text-xs text-neutral-400">Ưu tiên</span>
            </Link>
            <Link to="/tour-operator/media-review" className="flex items-center justify-between rounded-lg bg-neutral-50 px-3 py-2.5 hover:bg-neutral-100">
              <span className="text-neutral-700">Duyệt media chờ xử lý</span>
              <span className="text-xs text-neutral-400">1 mục</span>
            </Link>
            <Link to="/tour-operator/tours/TI-1804/plan/update" className="flex items-center justify-between rounded-lg bg-neutral-50 px-3 py-2.5 hover:bg-neutral-100">
              <span className="text-neutral-700">Cập nhật kế hoạch TI-1804 (bị trả lại)</span>
              <span className="text-xs text-neutral-400">Cần sửa</span>
            </Link>
          </div>
        </Card>
      </div>
    </DashboardLayout>
  )
}
