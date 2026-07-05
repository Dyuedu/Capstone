import { useParams } from 'react-router-dom'
import { CheckCircle2, Download, FileText } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { tourInstances } from '../data'

export default function GenerateReport() {
  const { id } = useParams()
  const tour = tourInstances.find((t) => t.id === id) ?? tourInstances[2]

  return (
    <DashboardLayout roleLabel="Lê Văn Sơn" roleSubLabel="Tour Operator Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[{ label: 'Tour được phân công', to: '/tour-operator/tours' }, { label: tour.id }, { label: 'Xuất báo cáo' }]}
        title="Xuất Báo cáo Vận hành Chính thức"
        description={`${tour.tour} · ${tour.school}`}
      />

      <Card className="max-w-xl text-center">
        <span className="mx-auto flex size-14 items-center justify-center rounded-full bg-emerald-50 text-emerald-500">
          <CheckCircle2 size={26} />
        </span>
        <p className="mt-4 text-base font-semibold text-neutral-900">Báo cáo đã được tạo thành công</p>
        <p className="mt-1 text-sm text-neutral-500">Bao gồm đầy đủ điểm danh, sự cố, tracker và kết quả checklist (BR-73).</p>

        <div className="mt-5 flex items-center justify-between rounded-lg bg-neutral-50 p-4 text-left">
          <span className="flex items-center gap-3 text-sm font-medium text-neutral-800">
            <FileText size={16} className="text-neutral-500" />
            BaoCao_VanHanh_{tour.id}.pdf
          </span>
          <Button size="sm" variant="outline" icon={<Download size={13} />}>Tải xuống</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
