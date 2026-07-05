import { useParams } from 'react-router-dom'
import { AlertTriangle, Info, MapPin, Radio } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { tourInstances, checkpointAttendance, liveAlerts, trackerSummary } from '../data'

export default function TourLiveDashboard() {
  const { id } = useParams()
  const tour = tourInstances.find((t) => t.id === id) ?? tourInstances[1]

  return (
    <DashboardLayout roleLabel="Lê Văn Sơn" roleSubLabel="Tour Operator Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[{ label: 'Tour được phân công', to: '/tour-operator/tours' }, { label: tour.id }]}
        title="Tour Live Dashboard"
        description={`${tour.tour} · ${tour.school}`}
        actions={<StatusPill status="LIVE" />}
      />

      <div className="grid gap-6 lg:grid-cols-[1.5fr_1fr]">
        <div className="space-y-6">
          <Card padded={false} className="overflow-hidden">
            <div className="relative h-[320px] bg-gradient-to-br from-neutral-100 via-neutral-50 to-neutral-100">
              <div className="absolute left-[30%] top-[45%] flex flex-col items-center">
                <span className="flex size-8 items-center justify-center rounded-full bg-neutral-950 text-white shadow-lg">
                  <Radio size={14} />
                </span>
                <span className="mt-1 rounded-full bg-white px-2 py-0.5 text-[10px] font-medium text-neutral-700 shadow-sm">
                  Xe 30F-882.15
                </span>
              </div>
              <div className="absolute left-[62%] top-[28%] flex flex-col items-center">
                <span className="flex size-6 items-center justify-center rounded-full bg-emerald-500 text-white shadow-lg">
                  <MapPin size={11} />
                </span>
                <span className="mt-1 rounded-full bg-white px-2 py-0.5 text-[10px] font-medium text-neutral-700 shadow-sm">
                  CP-03
                </span>
              </div>
              <p className="absolute bottom-3 left-3 text-[11px] text-neutral-400">
                Bản đồ minh hoạ vị trí xe theo thời gian thực
              </p>
            </div>
          </Card>

          <Card>
            <p className="text-sm font-semibold text-neutral-900">Điểm danh theo checkpoint</p>
            <div className="mt-4 space-y-2">
              {checkpointAttendance.map((c) => (
                <div key={c.checkpoint} className="flex items-center justify-between rounded-lg bg-neutral-50 px-3.5 py-2.5 text-sm">
                  <span className="text-neutral-700">{c.checkpoint}</span>
                  <span className="font-medium text-neutral-900">{c.present}/{c.total}</span>
                </div>
              ))}
            </div>
          </Card>
        </div>

        <div className="space-y-6">
          <Card>
            <p className="text-sm font-semibold text-neutral-900">Cảnh báo &amp; cập nhật</p>
            <div className="mt-4 space-y-2.5">
              {liveAlerts.map((a) => (
                <div key={a.id} className="flex items-start gap-2 rounded-lg bg-neutral-50 px-3 py-2.5 text-sm">
                  {a.level === 'warning' ? (
                    <AlertTriangle size={14} className="mt-0.5 shrink-0 text-amber-500" />
                  ) : (
                    <Info size={14} className="mt-0.5 shrink-0 text-blue-500" />
                  )}
                  <div>
                    <p className="text-neutral-700">{a.message}</p>
                    <p className="mt-0.5 text-xs text-neutral-400">{a.time}</p>
                  </div>
                </div>
              ))}
            </div>
          </Card>

          <Card>
            <p className="text-sm font-semibold text-neutral-900">Thiết bị định vị</p>
            <div className="mt-4 space-y-2.5">
              {trackerSummary.map((t) => (
                <div key={t.id} className="flex items-center justify-between rounded-lg bg-neutral-50 px-3 py-2.5 text-sm">
                  <div>
                    <p className="font-medium text-neutral-800">{t.id}</p>
                    <p className="text-xs text-neutral-400">{t.target}</p>
                  </div>
                  <span className="text-xs font-medium text-neutral-500">{t.battery}%</span>
                </div>
              ))}
            </div>
          </Card>
        </div>
      </div>
    </DashboardLayout>
  )
}
