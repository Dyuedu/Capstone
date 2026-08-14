import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { Calendar, FileText, Upload, Users } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Tabs from '../../../shared/components/Tabs'
import Card from '../../../shared/components/Card'
import StatusPill from '../../../shared/components/StatusPill'
import Button from '../../../shared/components/Button'
import EmptyState from '../../../shared/components/EmptyState'
import { navGroups } from '../nav'
import { bookings, students } from '../../../shared/data/mockData'

const TABS = ['Thông tin', 'Đề xuất', 'Hợp đồng', 'Danh sách HS', 'Lịch sử']

export default function BookingDetail() {
  const { id } = useParams()
  const booking = bookings.find((b) => b.id === id) ?? bookings[0]
  const [tab, setTab] = useState(TABS[0])

  return (
    <DashboardLayout roleLabel="Trần Minh Hải" roleSubLabel="Sales Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[{ label: 'Booking Queue', to: '/sales/bookings' }, { label: booking.id }]}
        title={booking.school}
        description={`${booking.tour} · ${booking.students} học sinh · Ngày tour dự kiến ${booking.date}`}
        actions={
          <>
            <StatusPill status={booking.status} />
            <Button to={`/sales/bookings/${booking.id}/update`} variant="outline" size="sm">
              Cập nhật
            </Button>
          </>
        }
      />

      <Tabs tabs={TABS} active={tab} onChange={setTab} />

      <div className="mt-6">
        {tab === 'Thông tin' && (
          <div className="grid gap-4 sm:grid-cols-2">
            <Card>
              <p className="flex items-center gap-2 text-xs font-medium uppercase tracking-wide text-neutral-400">
                <Calendar size={13} /> Thông tin tour
              </p>
              <div className="mt-3 space-y-2 text-sm text-neutral-700">
                <p>Gói tour: <span className="font-medium">{booking.tour}</span></p>
                <p>Ngày tour dự kiến: <span className="font-medium">{booking.date}</span></p>
                <p>Ngày tạo yêu cầu: <span className="font-medium">{booking.createdAt}</span></p>
              </div>
            </Card>
            <Card>
              <p className="flex items-center gap-2 text-xs font-medium uppercase tracking-wide text-neutral-400">
                <Users size={13} /> Thông tin trường
              </p>
              <div className="mt-3 space-y-2 text-sm text-neutral-700">
                <p>Trường: <span className="font-medium">{booking.school}</span></p>
                <p>Số học sinh dự kiến: <span className="font-medium">{booking.students}</span></p>
                <p>Nhân viên phụ trách: <span className="font-medium">{booking.sales}</span></p>
              </div>
            </Card>
          </div>
        )}

        {tab === 'Đề xuất' && (
          <Card>
            {booking.status === 'PENDING' ? (
              <EmptyState
                icon={FileText}
                title="Chưa có đề xuất nào"
                description="Tạo đề xuất/báo giá để gửi cho nhà trường sau khi tư vấn xong."
                action={<Button to={`/sales/bookings/${booking.id}/proposal/new`}>Tạo đề xuất</Button>}
              />
            ) : (
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-semibold text-neutral-900">Đề xuất #PRO-{booking.id.slice(-4)}</p>
                  <p className="mt-1 text-xs text-neutral-400">Gửi lúc {booking.createdAt} · Hiệu lực 7 ngày</p>
                </div>
                <Button to={`/sales/bookings/${booking.id}/proposal`} variant="outline" size="sm">Xem chi tiết</Button>
              </div>
            )}
          </Card>
        )}

        {tab === 'Hợp đồng' && (
          <Card>
            <EmptyState
              icon={Upload}
              title="Chưa upload hợp đồng"
              description="Chỉ upload hợp đồng sau khi đề xuất đã được nhà trường chấp nhận."
              action={<Button to={`/sales/bookings/${booking.id}/contract/upload`}>Upload hợp đồng</Button>}
            />
          </Card>
        )}

        {tab === 'Danh sách HS' && (
          <Card padded={false}>
            <div className="divide-y divide-neutral-100">
              {students.slice(0, 4).map((s) => (
                <div key={s.id} className="flex items-center justify-between px-5 py-3.5 text-sm">
                  <div>
                    <p className="font-medium text-neutral-900">{s.name}</p>
                    <p className="text-xs text-neutral-400">{s.id} · Lớp {s.class}</p>
                  </div>
                  <StatusPill status={s.face} />
                </div>
              ))}
            </div>
          </Card>
        )}

        {tab === 'Lịch sử' && (
          <Card padded={false}>
            <div className="divide-y divide-neutral-100 text-sm">
              <div className="flex items-center justify-between px-5 py-3.5">
                <span className="text-neutral-700">Booking được tạo — trạng thái <StatusPill status="PENDING" /></span>
                <span className="text-xs text-neutral-400">{booking.createdAt}</span>
              </div>
              <div className="flex items-center justify-between px-5 py-3.5">
                <span className="text-neutral-700">Nhân viên {booking.sales} tiếp nhận</span>
                <span className="text-xs text-neutral-400">{booking.createdAt}</span>
              </div>
            </div>
          </Card>
        )}
      </div>
    </DashboardLayout>
  )
}
