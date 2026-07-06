import { useParams } from 'react-router-dom'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { bookings, proposal } from '../data'

export default function ProposalReview() {
  const { id } = useParams()
  const booking = bookings.find((b) => b.id === id) ?? bookings[0]

  return (
    <DashboardLayout roleLabel="Vũ Kim Ngân" roleSubLabel="School Representative" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Booking List', to: '/school-rep/bookings' },
          { label: booking.id, to: `/school-rep/bookings/${booking.id}` },
          { label: 'Đề xuất' },
        ]}
        title={`Đề xuất #${proposal.id}`}
        description={`Gửi bởi ${proposal.sentBy} vào ${proposal.sentAt} · Dành cho ${booking.tour}`}
        actions={
          <>
            <StatusPill status={proposal.status} />
            <Button to={`/school-rep/bookings/${booking.id}/proposal/decide`} size="sm">
              Phản hồi đề xuất
            </Button>
          </>
        }
      />
      <Card className="max-w-2xl">
        <dl className="grid gap-4 text-sm sm:grid-cols-2">
          <div><dt className="text-neutral-400">Trường</dt><dd className="mt-1 font-medium text-neutral-900">{booking.school}</dd></div>
          <div><dt className="text-neutral-400">Gói tour</dt><dd className="mt-1 font-medium text-neutral-900">{booking.tour}</dd></div>
          <div><dt className="text-neutral-400">Giá / học sinh</dt><dd className="mt-1 font-medium text-neutral-900">{proposal.pricePerStudent}</dd></div>
          <div><dt className="text-neutral-400">Đặt cọc yêu cầu</dt><dd className="mt-1 font-medium text-neutral-900">{proposal.deposit}</dd></div>
          <div><dt className="text-neutral-400">Hạn thanh toán</dt><dd className="mt-1 font-medium text-neutral-900">{proposal.paymentDeadline}</dd></div>
          <div><dt className="text-neutral-400">Hiệu lực đến</dt><dd className="mt-1 font-medium text-neutral-900">{proposal.validUntil}</dd></div>
        </dl>
        <div className="mt-4 border-t border-neutral-100 pt-4">
          <p className="text-xs font-medium uppercase tracking-wide text-neutral-400">Điều khoản thanh toán</p>
          <p className="mt-1.5 text-sm text-neutral-700">{proposal.paymentTerms}</p>
        </div>
        <p className="mt-5 rounded-lg bg-neutral-50 p-3 text-xs text-neutral-500">
          Đề xuất sẽ tự động chuyển sang Expired nếu hết hiệu lực mà chưa được phản hồi. Sau khi Chấp nhận, đề xuất sẽ bị khóa và không thể chỉnh sửa (BR-112).
        </p>
      </Card>
    </DashboardLayout>
  )
}
