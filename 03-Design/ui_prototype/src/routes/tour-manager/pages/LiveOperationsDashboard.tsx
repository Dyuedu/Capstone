import { Link } from 'react-router-dom'
import { AlertTriangle, Battery, CheckCircle2, Circle, MapPin, Radio, Users } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { tourInstances, incidents, trackers, liveCheckpoints, livePositions } from '../data'

export default function LiveOperationsDashboard() {
  const liveTour = tourInstances.find((t) => t.status === 'LIVE') ?? tourInstances[0]
  const activeIncidents = incidents.filter((i) => i.tour === liveTour.id)

  return (
    <DashboardLayout roleLabel="Phạm Quang Huy" roleSubLabel="Tour Manager" navGroups={navGroups}>
      <PageHeader
        eyebrow="Tour Manager"
        title="Live Operations Dashboard"
        description={`Giám sát real-time · ${liveTour.tour} · ${liveTour.school} · ${liveTour.students} học sinh`}
        actions={<StatusPill status={liveTour.status} />}
      />

      <div className="grid gap-6 lg:grid-cols-[1.6fr_1fr]">
        <div className="space-y-6">
          {/* Map placeholder panel */}
          <Card padded={false} className="overflow-hidden">
            <div className="flex items-center justify-between border-b border-neutral-100 px-5 py-4">
              <p className="flex items-center gap-2 text-sm font-semibold text-neutral-900">
                <MapPin size={15} /> Vị trí phương tiện real-time (BR-50)
              </p>
              <span className="flex items-center gap-1.5 text-xs font-medium text-emerald-600">
                <span className="size-1.5 animate-pulse rounded-full bg-emerald-500" /> Đang cập nhật
              </span>
            </div>
            <div className="relative h-80 w-full overflow-hidden bg-[linear-gradient(135deg,#eef2f1_0%,#e4ece9_40%,#dbe6e1_100%)]">
              {/* fake road grid */}
              <svg className="absolute inset-0 h-full w-full opacity-40" xmlns="http://www.w3.org/2000/svg">
                <line x1="0" y1="30%" x2="100%" y2="55%" stroke="#a3a3a3" strokeWidth="3" />
                <line x1="10%" y1="0" x2="60%" y2="100%" stroke="#a3a3a3" strokeWidth="2" />
                <line x1="70%" y1="0" x2="30%" y2="100%" stroke="#a3a3a3" strokeWidth="2" />
                <line x1="0" y1="75%" x2="100%" y2="20%" stroke="#c4c4c4" strokeWidth="1.5" />
              </svg>
              {livePositions.map((pos) => (
                <div
                  key={pos.id}
                  className="absolute flex -translate-x-1/2 -translate-y-full flex-col items-center"
                  style={{ top: pos.top, left: pos.left }}
                >
                  <span className="whitespace-nowrap rounded-full bg-neutral-950 px-2.5 py-1 text-[10px] font-semibold text-white shadow">
                    {pos.label}
                  </span>
                  <span className="mt-1 flex size-4 items-center justify-center rounded-full border-2 border-white bg-emerald-500 shadow">
                    <span className="size-1.5 rounded-full bg-white" />
                  </span>
                </div>
              ))}
              <span className="absolute bottom-3 right-3 rounded-md bg-white/80 px-2 py-1 text-[10px] text-neutral-500 backdrop-blur">
                Bản đồ minh hoạ — không dùng dữ liệu bản đồ thật
              </span>
            </div>
          </Card>

          {/* Checkpoint attendance */}
          <Card padded={false}>
            <div className="flex items-center justify-between border-b border-neutral-100 px-5 py-4">
              <p className="flex items-center gap-2 text-sm font-semibold text-neutral-900">
                <Users size={15} /> Điểm danh theo checkpoint
              </p>
            </div>
            <div className="divide-y divide-neutral-100">
              {liveCheckpoints.map((cp) => (
                <div key={cp.id} className="flex items-center justify-between px-5 py-3.5 text-sm">
                  <div className="flex items-center gap-2.5">
                    {cp.status === 'DONE' && <CheckCircle2 size={16} className="text-emerald-500" />}
                    {cp.status === 'IN_PROGRESS' && <Radio size={16} className="text-blue-500" />}
                    {cp.status === 'PENDING' && <Circle size={16} className="text-neutral-300" />}
                    <div>
                      <p className="font-medium text-neutral-900">{cp.name}</p>
                      <p className="text-xs text-neutral-400">{cp.time}</p>
                    </div>
                  </div>
                  <span
                    className={`text-sm font-medium ${
                      cp.present < cp.total && cp.status !== 'PENDING' ? 'text-amber-600' : 'text-neutral-700'
                    }`}
                  >
                    {cp.status === 'PENDING' ? '—' : `${cp.present}/${cp.total} HS`}
                  </span>
                </div>
              ))}
            </div>
          </Card>
        </div>

        {/* Incident feed sidebar */}
        <div className="space-y-6">
          <Card padded={false}>
            <div className="flex items-center justify-between border-b border-neutral-100 px-5 py-4">
              <p className="flex items-center gap-2 text-sm font-semibold text-neutral-900">
                <AlertTriangle size={15} /> Feed sự cố
              </p>
              <Link to="/tour-manager/incidents" className="text-xs font-medium text-neutral-500 hover:text-neutral-950">
                Xem tất cả
              </Link>
            </div>
            <div className="divide-y divide-neutral-100">
              {activeIncidents.length === 0 && (
                <p className="px-5 py-6 text-sm text-neutral-400">Chưa ghi nhận sự cố nào cho tour này.</p>
              )}
              {activeIncidents.map((inc) => (
                <Link
                  key={inc.id}
                  to={`/tour-manager/incidents/${inc.id}`}
                  className={`block px-5 py-3.5 hover:bg-neutral-50 ${inc.severity === 'CRITICAL' ? 'bg-red-50/70' : ''}`}
                >
                  <div className="flex items-center justify-between">
                    <p className="text-sm font-medium text-neutral-900">{inc.type.replaceAll('_', ' ')}</p>
                    <StatusPill status={inc.severity} />
                  </div>
                  <p className="mt-1 text-xs text-neutral-400">{inc.location} · {inc.time}</p>
                </Link>
              ))}
            </div>
          </Card>

          <Card>
            <p className="flex items-center gap-2 text-sm font-semibold text-neutral-900">
              <Battery size={15} /> Thiết bị định vị (BR-51)
            </p>
            <div className="mt-3 space-y-2.5">
              {trackers.map((t) => (
                <div key={t.id} className="flex items-center justify-between rounded-lg bg-neutral-50 px-3 py-2.5 text-sm">
                  <div>
                    <p className="font-medium text-neutral-800">{t.deviceCode}</p>
                    <p className="text-xs text-neutral-400">{t.target}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className={`text-xs font-medium ${t.battery < 20 ? 'text-red-500' : 'text-neutral-500'}`}>{t.battery}%</span>
                    <StatusPill status={t.status} />
                  </div>
                </div>
              ))}
            </div>
          </Card>
        </div>
      </div>
    </DashboardLayout>
  )
}
