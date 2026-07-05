import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { CheckCircle2, XCircle } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { bookings, proposal } from '../data'

export default function ProposalDecision() {
  const { id } = useParams()
  const booking = bookings.find((b) => b.id === id) ?? bookings[0]
  const [decision, setDecision] = useState<'accept' | 'reject' | null>(null)

  return (
    <DashboardLayout roleLabel="Vũ Kim Ngân" roleSubLabel="School Representative" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Booking List', to: '/school-rep/bookings' },
          { label: booking.id, to: `/school-rep/bookings/${booking.id}` },
          { label: proposal.id, to: `/school-rep/bookings/${booking.id}/proposal` },
          { label: 'Phản hồi' },
        ]}
        title="Chấp nhận hoặc Từ chối Đề xuất"
        description={`${proposal.id} · ${proposal.pricePerStudent}/học sinh · Đặt cọc ${proposal.deposit}`}
      />
      <Card className="max-w-xl">
        <div className="grid gap-3 sm:grid-cols-2">
          <button
            onClick={() => setDecision('accept')}
            className={`flex flex-col items-center gap-2 rounded-xl border-2 px-4 py-6 text-center transition-colors ${
              decision === 'accept' ? 'border-emerald-500 bg-emerald-50' : 'border-neutral-200 hover:bg-neutral-50'
            }`}
          >
            <CheckCircle2 size={22} className="text-emerald-500" />
            <span className="text-sm font-semibold text-neutral-900">Chấp nhận đề xuất</span>
            <span className="text-xs text-neutral-500">Đề xuất sẽ bị khóa, không thể chỉnh sửa (BR-112)</span>
          </button>
          <button
            onClick={() => setDecision('reject')}
            className={`flex flex-col items-center gap-2 rounded-xl border-2 px-4 py-6 text-center transition-colors ${
              decision === 'reject' ? 'border-red-500 bg-red-50' : 'border-neutral-200 hover:bg-neutral-50'
            }`}
          >
            <XCircle size={22} className="text-red-500" />
            <span className="text-sm font-semibold text-neutral-900">Từ chối đề xuất</span>
            <span className="text-xs text-neutral-500">Đề xuất sẽ bị void, Sales Staff nhận thông báo (BR-110)</span>
          </button>
        </div>

        {decision === 'reject' && (
          <label className="mt-5 block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Lý do từ chối</span>
            <textarea
              rows={4}
              className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none"
              placeholder="Ví dụ: mức giá vượt ngân sách nhà trường, cần điều chỉnh lịch trình phù hợp hơn..."
            />
          </label>
        )}

        <div className="mt-5 flex gap-2">
          {decision ? (
            <Button to={`/school-rep/bookings/${booking.id}`} variant={decision === 'reject' ? 'danger' : 'dark'}>
              {decision === 'reject' ? 'Xác nhận từ chối' : 'Xác nhận chấp nhận'}
            </Button>
          ) : (
            <Button variant="light" disabled>
              Chọn một phương án ở trên
            </Button>
          )}
          <Button to={`/school-rep/bookings/${booking.id}/proposal`} variant="ghost">Quay lại</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
