import { useParams } from 'react-router-dom'
import { CheckCircle2, UploadCloud } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { tourInstances, students } from '../data'

export default function PrepareAttendanceList() {
  const { id } = useParams()
  const tour = tourInstances.find((t) => t.id === id) ?? tourInstances[0]

  return (
    <DashboardLayout roleLabel="Lê Văn Sơn" roleSubLabel="Tour Operator Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Tour được phân công', to: '/tour-operator/tours' },
          { label: tour.id, to: `/tour-operator/tours/${tour.id}` },
          { label: 'Kế hoạch vận hành', to: `/tour-operator/tours/${tour.id}/plan` },
          { label: 'Danh sách điểm danh' },
        ]}
        title="Chuẩn bị danh sách điểm danh"
        description="Danh sách được tự động lấy từ roster nhà trường đã upload. Rà soát và xác nhận trước khi lưu."
        actions={
          <Button variant="outline" size="sm" icon={<UploadCloud size={14} />}>
            Upload lại roster
          </Button>
        }
      />

      <div className="mb-4 flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-xs text-emerald-700">
        <CheckCircle2 size={14} />
        Đã lấy {students.length} học sinh từ roster của {tour.school}. Khớp với sĩ số dự kiến {tour.students} HS.
      </div>

      <Card padded={false}>
        <div className="divide-y divide-neutral-100">
          {students.map((s) => (
            <div key={s.id} className="flex items-center justify-between px-5 py-3.5 text-sm">
              <div>
                <p className="font-medium text-neutral-900">{s.name}</p>
                <p className="text-xs text-neutral-400">{s.id} · Lớp {s.class} · {s.medical ? 'Có ghi chú y tế' : 'Không có ghi chú y tế'}</p>
              </div>
              <StatusPill status={s.face} />
            </div>
          ))}
        </div>
      </Card>

      <div className="mt-5 flex gap-2">
        <Button to={`/tour-operator/tours/${tour.id}/plan`}>Xác nhận danh sách</Button>
        <Button to={`/tour-operator/tours/${tour.id}/plan`} variant="ghost">Huỷ</Button>
      </div>
    </DashboardLayout>
  )
}
