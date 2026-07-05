import { useParams } from 'react-router-dom'
import { AlertTriangle, CheckCircle2 } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { bookings, rosterValidationResult } from '../data'

export default function RosterValidationResult() {
  const { id } = useParams()
  const booking = bookings.find((b) => b.id === id) ?? bookings[0]
  const result = rosterValidationResult
  const hasFlags = result.flaggedRows.length > 0

  return (
    <DashboardLayout roleLabel="Vũ Kim Ngân" roleSubLabel="School Representative" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Booking List', to: '/school-rep/bookings' },
          { label: booking.id, to: `/school-rep/bookings/${booking.id}` },
          { label: 'Kết quả kiểm tra' },
        ]}
        title="Kết quả Kiểm tra Danh sách Học sinh"
        description={`File: ${result.fileName} · Tải lên lúc ${result.uploadedAt}`}
      />

      <Card className="max-w-2xl">
        <div className="flex items-center gap-3 rounded-lg bg-emerald-50 p-4">
          <span className="flex size-10 items-center justify-center rounded-full bg-white shadow-sm">
            <CheckCircle2 size={18} className="text-emerald-500" />
          </span>
          <div>
            <p className="text-sm font-medium text-neutral-900">
              {result.validRows}/{result.totalRows} dòng hợp lệ đã được ghi nhận
            </p>
            <p className="text-xs text-neutral-500">Danh sách học sinh hợp lệ đã được lưu vào booking {booking.id}.</p>
          </div>
        </div>

        {hasFlags && (
          <div className="mt-5">
            <p className="flex items-center gap-1.5 text-sm font-semibold text-amber-700">
              <AlertTriangle size={15} /> {result.flaggedRows.length} dòng cần chỉnh sửa
            </p>
            <div className="mt-3 overflow-hidden rounded-xl border border-neutral-200">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b border-neutral-200 bg-neutral-50/60">
                    <th className="px-4 py-2.5 text-xs font-semibold uppercase tracking-wide text-neutral-400">Dòng</th>
                    <th className="px-4 py-2.5 text-xs font-semibold uppercase tracking-wide text-neutral-400">Mã HS</th>
                    <th className="px-4 py-2.5 text-xs font-semibold uppercase tracking-wide text-neutral-400">Họ tên</th>
                    <th className="px-4 py-2.5 text-xs font-semibold uppercase tracking-wide text-neutral-400">Lỗi</th>
                  </tr>
                </thead>
                <tbody>
                  {result.flaggedRows.map((row) => (
                    <tr key={row.row} className="border-b border-neutral-100 last:border-0">
                      <td className="px-4 py-3 text-neutral-700">{row.row}</td>
                      <td className="px-4 py-3 font-medium text-neutral-900">{row.id}</td>
                      <td className="px-4 py-3 text-neutral-700">{row.name}</td>
                      <td className="px-4 py-3 text-amber-700">{row.error}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="mt-3 text-xs text-neutral-400">
              Sửa lại các dòng bị đánh dấu trong file gốc và tải lên lại để hoàn tất danh sách (BR-05, BR-06, BR-07).
            </p>
          </div>
        )}

        <div className="mt-5 flex gap-2">
          {hasFlags && (
            <Button to={`/school-rep/bookings/${booking.id}/roster/upload`}>Tải lại file đã sửa</Button>
          )}
          <Button to={`/school-rep/bookings/${booking.id}`} variant={hasFlags ? 'ghost' : 'dark'}>
            Quay về Booking Detail
          </Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
