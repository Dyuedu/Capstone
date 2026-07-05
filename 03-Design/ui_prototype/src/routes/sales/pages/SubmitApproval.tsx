import { useParams } from 'react-router-dom'
import { CheckCircle2, FileText } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { bookings } from '../../../shared/data/mockData'

export default function SubmitApproval() {
  const { id } = useParams()
  const booking = bookings.find((b) => b.id === id) ?? bookings[0]

  return (
    <DashboardLayout roleLabel="Trần Minh Hải" roleSubLabel="Sales Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Booking Queue', to: '/sales/bookings' },
          { label: booking.id, to: `/sales/bookings/${booking.id}` },
          { label: 'Gửi duyệt' },
        ]}
        title="Gửi Hợp đồng cho Tour Manager duyệt"
      />
      <Card className="max-w-xl">
        <div className="flex items-center gap-3 rounded-lg bg-neutral-50 p-4">
          <span className="flex size-10 items-center justify-center rounded-full bg-white shadow-sm">
            <FileText size={16} className="text-neutral-600" />
          </span>
          <div>
            <p className="text-sm font-medium text-neutral-900">Hop_dong_{booking.id}.pdf</p>
            <p className="text-xs text-neutral-400">Đã upload thành công · 1.2 MB</p>
          </div>
        </div>
        <p className="mt-4 flex items-start gap-2 text-xs text-neutral-500">
          <CheckCircle2 size={14} className="mt-0.5 shrink-0 text-emerald-500" />
          Sales Staff không thể tự duyệt hợp đồng (BR-12). Sau khi gửi, Tour Manager sẽ nhận thông báo để xem xét.
        </p>
        <div className="mt-5 flex gap-2">
          <Button to={`/sales/bookings/${booking.id}`}>Gửi cho Tour Manager</Button>
          <Button to={`/sales/bookings/${booking.id}/contract/upload`} variant="ghost">Quay lại</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
