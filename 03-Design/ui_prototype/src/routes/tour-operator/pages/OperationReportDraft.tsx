import { useParams } from 'react-router-dom'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { tourInstances, checkpointAttendance, trackerSummary, checklistResults } from '../data'

export default function OperationReportDraft() {
  const { id } = useParams()
  const tour = tourInstances.find((t) => t.id === id) ?? tourInstances[2]

  return (
    <DashboardLayout roleLabel="Lê Văn Sơn" roleSubLabel="Tour Operator Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[{ label: 'Tour được phân công', to: '/tour-operator/tours' }, { label: tour.id }, { label: 'Bản thảo báo cáo' }]}
        title="Bản thảo Báo cáo Vận hành"
        description={`${tour.tour} · ${tour.school} · Tour đã COMPLETED, sẵn sàng tổng hợp báo cáo (BR-105)`}
      />

      <div className="grid gap-5 sm:grid-cols-2">
        <Card>
          <p className="text-sm font-semibold text-neutral-900">Điểm danh theo checkpoint</p>
          <div className="mt-3 space-y-2 text-sm">
            {checkpointAttendance.map((c) => (
              <div key={c.checkpoint} className="flex items-center justify-between rounded-lg bg-neutral-50 px-3 py-2">
                <span className="text-neutral-700">{c.checkpoint}</span>
                <span className="font-medium text-neutral-900">{c.present}/{c.total}</span>
              </div>
            ))}
          </div>
        </Card>
        <Card>
          <p className="text-sm font-semibold text-neutral-900">Tổng hợp tracker</p>
          <div className="mt-3 space-y-2 text-sm">
            {trackerSummary.map((t) => (
              <div key={t.id} className="rounded-lg bg-neutral-50 px-3 py-2">
                <p className="font-medium text-neutral-800">{t.id} · {t.target}</p>
                <p className="text-xs text-neutral-500">Pin cuối chuyến: {t.battery}%</p>
              </div>
            ))}
          </div>
        </Card>
        <Card className="sm:col-span-2">
          <p className="text-sm font-semibold text-neutral-900">Kết quả checklist</p>
          <div className="mt-3 space-y-2 text-sm">
            {checklistResults.map((c) => (
              <div key={c.item} className="flex items-center justify-between rounded-lg bg-neutral-50 px-3 py-2">
                <span className="text-neutral-700">{c.item}</span>
                <span className="font-medium text-emerald-600">{c.result}</span>
              </div>
            ))}
          </div>
        </Card>
      </div>

      <div className="mt-5 flex gap-2">
        <Button to={`/tour-operator/tours/${tour.id}/report/generate`}>Tiếp tục xuất báo cáo</Button>
        <Button to={`/tour-operator/tours/${tour.id}`} variant="ghost">Quay lại</Button>
      </div>
    </DashboardLayout>
  )
}
