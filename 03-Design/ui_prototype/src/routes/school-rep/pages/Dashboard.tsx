import { Bell, CalendarCheck2, ClipboardList, PlusCircle } from 'lucide-react'
import { Link } from 'react-router-dom'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import StatCard from '../../../shared/components/StatCard'
import Card from '../../../shared/components/Card'
import StatusPill from '../../../shared/components/StatusPill'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { myBookings, notifications } from '../data'

export default function Dashboard() {
  const active = myBookings.filter((b) => b.status !== 'COMPLETED')
  const pendingAction = myBookings.filter((b) => b.status === 'PROPOSAL_SENT' || b.status === 'PENDING')

  return (
    <DashboardLayout roleLabel="Vũ Kim Ngân" roleSubLabel="School Representative" navGroups={navGroups}>
      <PageHeader
        eyebrow="THCS Nguyễn Trãi"
        title="Xin chào, cô Ngân"
        description="Tổng quan booking hiện tại của trường và các việc cần xử lý."
        actions={
          <Button to="/school-rep/tours" icon={<PlusCircle size={16} />}>
            Đặt tour mới
          </Button>
        }
      />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard icon={ClipboardList} label="Booking đang xử lý" value={String(active.length)} hint="Chưa hoàn thành" />
        <StatCard icon={Bell} label="Cần phản hồi" value={String(pendingAction.length)} tone="warning" hint="Đề xuất / yêu cầu mới" />
        <StatCard icon={CalendarCheck2} label="Tour sắp diễn ra" value="1" hint="Trong 30 ngày tới" tone="success" />
        <StatCard icon={ClipboardList} label="Tổng booking" value={String(myBookings.length)} hint="Từ trước tới nay" />
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-[1.6fr_1fr]">
        <Card padded={false}>
          <div className="flex items-center justify-between border-b border-neutral-100 p-5">
            <p className="text-sm font-semibold text-neutral-900">Booking gần đây</p>
            <Link to="/school-rep/bookings" className="text-xs font-medium text-neutral-500 hover:text-neutral-950">
              Xem tất cả
            </Link>
          </div>
          <div className="divide-y divide-neutral-100">
            {myBookings.map((b) => (
              <Link key={b.id} to={`/school-rep/bookings/${b.id}`} className="flex items-center justify-between px-5 py-4 hover:bg-neutral-50">
                <div>
                  <p className="text-sm font-medium text-neutral-900">{b.tour}</p>
                  <p className="mt-0.5 text-xs text-neutral-400">{b.id} · {b.students} HS · Ngày tour {b.date}</p>
                </div>
                <StatusPill status={b.status} />
              </Link>
            ))}
          </div>
        </Card>

        <Card padded={false}>
          <div className="flex items-center justify-between border-b border-neutral-100 p-5">
            <p className="text-sm font-semibold text-neutral-900">Thông báo mới</p>
            <Link to="/school-rep/notifications" className="text-xs font-medium text-neutral-500 hover:text-neutral-950">
              Xem tất cả
            </Link>
          </div>
          <div className="divide-y divide-neutral-100">
            {notifications.slice(0, 3).map((n) => (
              <div key={n.id} className="px-5 py-3.5">
                <p className="text-sm text-neutral-800">{n.title}</p>
                <p className="mt-0.5 text-xs text-neutral-400">{n.time}</p>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </DashboardLayout>
  )
}
