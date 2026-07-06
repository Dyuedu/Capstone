import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { Calendar, ClipboardList, FileText, MessageSquareText, Upload, Users } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Tabs from '../../../shared/components/Tabs'
import Card from '../../../shared/components/Card'
import StatusPill from '../../../shared/components/StatusPill'
import Button from '../../../shared/components/Button'
import EmptyState from '../../../shared/components/EmptyState'
import { navGroups } from '../nav'
import { bookings } from '../data'
import { students } from '../../../shared/data/mockData'

const TABS = ['Thông tin', 'Danh sách HS', 'Đề xuất', 'Kế hoạch']

export default function BookingDetail() {
  const { id } = useParams()
  const booking = bookings.find((b) => b.id === id) ?? bookings[0]
  const [tab, setTab] = useState(TABS[0])

  const canUploadRoster = ['IN_CONSULTATION', 'PROPOSAL_SENT', 'CONTRACT_UPLOADED', 'CONFIRMED'].includes(booking.status)
  const hasProposal = ['PROPOSAL_SENT', 'CONTRACT_UPLOADED', 'CONFIRMED', 'COMPLETED'].includes(booking.status)
  const hasPlan = ['CONFIRMED', 'COMPLETED'].includes(booking.status)
  const isCompleted = booking.status === 'COMPLETED'

  return (
    <DashboardLayout roleLabel="Vũ Kim Ngân" roleSubLabel="School Representative" navGroups={navGroups}>
      <PageHeader
        crumbs={[{ label: 'Booking List', to: '/school-rep/bookings' }, { label: booking.id }]}
        title={booking.tour}
        description={`${booking.id} · ${booking.students} học sinh · Ngày tour dự kiến ${booking.date}`}
        actions={
          <>
            <StatusPill status={booking.status} />
            {isCompleted && (
              <Button to={`/school-rep/bookings/${booking.id}/feedback`} size="sm">
                Gửi phản hồi
              </Button>
            )}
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
            <Card className="sm:col-span-2">
              <p className="text-xs font-medium uppercase tracking-wide text-neutral-400">Lịch sử trạng thái</p>
              <div className="mt-3 space-y-3 text-sm">
                <div className="flex items-center justify-between rounded-lg bg-neutral-50 px-3 py-2.5">
                  <span className="text-neutral-700">Booking được tạo — <StatusPill status="PENDING" /></span>
                  <span className="text-xs text-neutral-400">{booking.createdAt}</span>
                </div>
                <div className="flex items-center justify-between rounded-lg bg-neutral-50 px-3 py-2.5">
                  <span className="text-neutral-700">Trạng thái hiện tại — <StatusPill status={booking.status} /></span>
                  <span className="text-xs text-neutral-400">Cập nhật gần nhất</span>
                </div>
              </div>
              <p className="mt-3 text-xs text-neutral-400">Trạng thái booking chuyển tuần tự, không được bỏ bước (BR-117/BR-118).</p>
            </Card>
          </div>
        )}

        {tab === 'Danh sách HS' && (
          <Card padded={false}>
            {canUploadRoster ? (
              <>
                <div className="flex items-center justify-between border-b border-neutral-100 p-5">
                  <p className="text-sm font-semibold text-neutral-900">Danh sách học sinh đã upload</p>
                  <Button to={`/school-rep/bookings/${booking.id}/roster/upload`} variant="outline" size="sm" icon={<Upload size={14} />}>
                    Upload danh sách
                  </Button>
                </div>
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
              </>
            ) : (
              <div className="p-5">
                <EmptyState
                  icon={ClipboardList}
                  title="Chưa thể upload danh sách học sinh"
                  description="Chỉ có thể upload sau khi booking được Sales Staff tiếp nhận tư vấn (trạng thái từ In Consultation trở lên)."
                />
              </div>
            )}
          </Card>
        )}

        {tab === 'Đề xuất' && (
          <Card>
            {hasProposal ? (
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-semibold text-neutral-900">Đề xuất #PRO-{booking.id.slice(-4)}</p>
                  <p className="mt-1 text-xs text-neutral-400">Gửi lúc {booking.createdAt} · Hiệu lực 7 ngày</p>
                </div>
                <Button to={`/school-rep/bookings/${booking.id}/proposal`} variant="outline" size="sm">Xem chi tiết</Button>
              </div>
            ) : (
              <EmptyState
                icon={FileText}
                title="Chưa có đề xuất nào"
                description="Sales Staff sẽ gửi đề xuất/báo giá sau khi hoàn tất tư vấn với trường."
              />
            )}
          </Card>
        )}

        {tab === 'Kế hoạch' && (
          <Card>
            {hasPlan ? (
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-semibold text-neutral-900">Kế hoạch vận hành đã sẵn sàng</p>
                  <p className="mt-1 text-xs text-neutral-400">Xem lịch trình, xe, hướng dẫn viên và xác nhận số học sinh cuối cùng.</p>
                </div>
                <Button to={`/school-rep/bookings/${booking.id}/plan`} variant="outline" size="sm">Xem kế hoạch</Button>
              </div>
            ) : (
              <EmptyState
                icon={MessageSquareText}
                title="Chưa có kế hoạch vận hành"
                description="Kế hoạch sẽ được Tour Operator chuẩn bị sau khi hợp đồng được duyệt."
              />
            )}
          </Card>
        )}
      </div>
    </DashboardLayout>
  )
}
