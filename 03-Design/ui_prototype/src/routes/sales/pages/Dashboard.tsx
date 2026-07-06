import { AlertCircle, Clock, FileText, TrendingUp } from 'lucide-react'
import { Link } from 'react-router-dom'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import StatCard from '../../../shared/components/StatCard'
import Card from '../../../shared/components/Card'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { bookings } from '../../../shared/data/mockData'

export default function Dashboard() {
  const pending = bookings.filter((b) => b.status === 'PENDING' || b.status === 'IN_CONSULTATION')

  return (
    <DashboardLayout roleLabel="Trần Minh Hải" roleSubLabel="Sales Staff" navGroups={navGroups}>
      <PageHeader
        eyebrow="Sales Staff"
        title="Xin chào, Hải 👋"
        description="Tổng quan booking đang xử lý và hiệu suất bán hàng tháng này."
      />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard icon={Clock} label="Chờ xử lý" value="3" hint="Booking mới trong 48h" tone="warning" />
        <StatCard icon={FileText} label="Đề xuất đã gửi" value="7" hint="Đang chờ trường phản hồi" />
        <StatCard icon={TrendingUp} label="Tỷ lệ chốt hợp đồng" value="68%" hint="+4% so với tháng trước" tone="success" />
        <StatCard icon={AlertCircle} label="Cần theo dõi" value="1" hint="Đề xuất sắp hết hạn" tone="danger" />
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-[1.6fr_1fr]">
        <Card padded={false}>
          <div className="flex items-center justify-between border-b border-neutral-100 p-5">
            <p className="text-sm font-semibold text-neutral-900">Booking cần xử lý</p>
            <Link to="/sales/bookings" className="text-xs font-medium text-neutral-500 hover:text-neutral-950">
              Xem tất cả
            </Link>
          </div>
          <div className="divide-y divide-neutral-100">
            {pending.map((b) => (
              <Link key={b.id} to={`/sales/bookings/${b.id}`} className="flex items-center justify-between px-5 py-4 hover:bg-neutral-50">
                <div>
                  <p className="text-sm font-medium text-neutral-900">{b.school}</p>
                  <p className="mt-0.5 text-xs text-neutral-400">{b.id} · {b.tour} · {b.students} HS</p>
                </div>
                <StatusPill status={b.status} />
              </Link>
            ))}
          </div>
        </Card>

        <Card>
          <p className="text-sm font-semibold text-neutral-900">Lịch hẹn tư vấn hôm nay</p>
          <div className="mt-4 space-y-3 text-sm">
            <div className="flex items-center justify-between rounded-lg bg-neutral-50 px-3 py-2.5">
              <span className="text-neutral-700">THCS Nguyễn Trãi</span>
              <span className="text-xs text-neutral-400">09:30</span>
            </div>
            <div className="flex items-center justify-between rounded-lg bg-neutral-50 px-3 py-2.5">
              <span className="text-neutral-700">Tiểu học Kim Đồng</span>
              <span className="text-xs text-neutral-400">14:00</span>
            </div>
          </div>
        </Card>
      </div>
    </DashboardLayout>
  )
}
