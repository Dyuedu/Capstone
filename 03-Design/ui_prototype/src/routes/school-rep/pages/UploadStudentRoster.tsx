import { useParams } from 'react-router-dom'
import { Download, FileUp } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { bookings } from '../data'

export default function UploadStudentRoster() {
  const { id } = useParams()
  const booking = bookings.find((b) => b.id === id) ?? bookings[0]

  return (
    <DashboardLayout roleLabel="Vũ Kim Ngân" roleSubLabel="School Representative" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Booking List', to: '/school-rep/bookings' },
          { label: booking.id, to: `/school-rep/bookings/${booking.id}` },
          { label: 'Upload danh sách HS' },
        ]}
        title="Upload Danh sách Học sinh"
        description={`Dành cho ${booking.tour} · ${booking.students} học sinh dự kiến`}
      />
      <Card className="max-w-xl">
        <div className="flex items-center justify-between rounded-lg bg-neutral-50 p-4">
          <div>
            <p className="text-sm font-medium text-neutral-900">Chưa có file mẫu?</p>
            <p className="text-xs text-neutral-400">Tải template Excel chuẩn để điền thông tin học sinh.</p>
          </div>
          <Button variant="outline" size="sm" icon={<Download size={14} />}>
            Tải template
          </Button>
        </div>

        <div className="mt-5 flex flex-col items-center justify-center rounded-xl border-2 border-dashed border-neutral-200 px-6 py-14 text-center">
          <span className="mb-4 flex size-12 items-center justify-center rounded-full bg-neutral-100">
            <FileUp size={20} className="text-neutral-500" />
          </span>
          <p className="text-sm font-medium text-neutral-800">Kéo thả file Excel/CSV vào đây</p>
          <p className="mt-1 text-xs text-neutral-400">hoặc bấm để chọn file — hỗ trợ .xlsx, .csv, tối đa 5MB</p>
          <Button variant="outline" size="sm" className="mt-4">Chọn file</Button>
        </div>

        <p className="mt-4 text-xs text-neutral-400">
          Hệ thống sẽ kiểm tra định dạng, trường bắt buộc và trùng mã học sinh trước khi xác nhận (BR-05, BR-06, BR-07).
        </p>

        <div className="mt-5 flex gap-2">
          <Button to={`/school-rep/bookings/${booking.id}/roster/result`}>Tải lên & Kiểm tra</Button>
          <Button to={`/school-rep/bookings/${booking.id}`} variant="ghost">Huỷ</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
