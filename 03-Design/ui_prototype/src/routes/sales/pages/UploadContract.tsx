import { useParams } from 'react-router-dom'
import { FileUp } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { bookings } from '../../../shared/data/mockData'

export default function UploadContract() {
  const { id } = useParams()
  const booking = bookings.find((b) => b.id === id) ?? bookings[0]

  return (
    <DashboardLayout roleLabel="Trần Minh Hải" roleSubLabel="Sales Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Booking Queue', to: '/sales/bookings' },
          { label: booking.id, to: `/sales/bookings/${booking.id}` },
          { label: 'Upload hợp đồng' },
        ]}
        title="Upload Hợp đồng"
        description={`Đề xuất đã được ${booking.school} chấp nhận. Upload file hợp đồng PDF để gửi Tour Manager duyệt.`}
      />
      <Card className="max-w-xl">
        <div className="flex flex-col items-center justify-center rounded-xl border-2 border-dashed border-neutral-200 px-6 py-14 text-center">
          <span className="mb-4 flex size-12 items-center justify-center rounded-full bg-neutral-100">
            <FileUp size={20} className="text-neutral-500" />
          </span>
          <p className="text-sm font-medium text-neutral-800">Kéo thả file PDF hợp đồng vào đây</p>
          <p className="mt-1 text-xs text-neutral-400">hoặc bấm để chọn file — tối đa 10MB</p>
          <Button variant="outline" size="sm" className="mt-4">Chọn file</Button>
        </div>
        <div className="mt-5 flex gap-2">
          <Button to={`/sales/bookings/${booking.id}/contract/submit`}>Tiếp tục</Button>
          <Button to={`/sales/bookings/${booking.id}`} variant="ghost">Huỷ</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
