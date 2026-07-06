import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { AlertOctagon, CheckCircle2, Clock, MapPin, ShieldAlert, Siren } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { incidents, incidentTimelines, mediaQueue } from '../data'

export default function IncidentDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const incident = incidents.find((i) => i.id === id) ?? incidents[0]
  const timeline = incidentTimelines[incident.id] ?? []
  const evidence = mediaQueue.filter((m) => m.tour === incident.tour).slice(0, 3)

  const [resolving, setResolving] = useState(false)
  const [summary, setSummary] = useState('')
  const isMissingStudent = incident.type === 'MISSING_STUDENT'

  return (
    <DashboardLayout roleLabel="Phạm Quang Huy" roleSubLabel="Tour Manager" navGroups={navGroups}>
      <PageHeader
        crumbs={[{ label: 'Incident Management', to: '/tour-manager/incidents' }, { label: incident.id }]}
        title={incident.type.replaceAll('_', ' ')}
        description={`${incident.location} · ${incident.time} · Báo cáo bởi ${incident.reporter}`}
        actions={
          <>
            <StatusPill status={incident.severity} />
            <StatusPill status={incident.status} />
          </>
        }
      />

      {isMissingStudent && (
        <div className="mb-6 flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 px-5 py-4">
          <Siren size={20} className="mt-0.5 shrink-0 text-red-600" />
          <div>
            <p className="text-sm font-semibold text-red-700">Cảnh báo Học sinh mất tích — Auto-escalation đang hoạt động</p>
            <p className="mt-1 text-xs text-red-600">
              Mức độ nghiêm trọng của sự cố này sẽ tự động tăng lên nếu không được xử lý trong vòng 10 phút kể từ khi ghi nhận (BR-43).
              Vui lòng acknowledge và triển khai phương án tìm kiếm ngay lập tức.
            </p>
          </div>
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-[1.4fr_1fr]">
        <div className="space-y-4">
          <Card>
            <p className="text-sm font-semibold text-neutral-900">Chi tiết sự cố</p>
            <dl className="mt-3 grid gap-3 text-sm sm:grid-cols-2">
              <div><dt className="text-xs text-neutral-400">Loại sự cố</dt><dd className="mt-0.5 font-medium text-neutral-800">{incident.type.replaceAll('_', ' ')}</dd></div>
              <div><dt className="text-xs text-neutral-400">Mức độ</dt><dd className="mt-0.5"><StatusPill status={incident.severity} /></dd></div>
              <div><dt className="text-xs text-neutral-400">Thời gian</dt><dd className="mt-0.5 flex items-center gap-1.5 font-medium text-neutral-800"><Clock size={13} />{incident.time}</dd></div>
              <div><dt className="text-xs text-neutral-400">Vị trí</dt><dd className="mt-0.5 flex items-center gap-1.5 font-medium text-neutral-800"><MapPin size={13} />{incident.location}</dd></div>
              <div><dt className="text-xs text-neutral-400">Tour liên quan</dt><dd className="mt-0.5 font-medium text-neutral-800">{incident.tour}</dd></div>
              <div><dt className="text-xs text-neutral-400">Người báo cáo</dt><dd className="mt-0.5 font-medium text-neutral-800">{incident.reporter}</dd></div>
            </dl>
            <p className="mt-4 rounded-lg bg-neutral-50 p-3 text-sm text-neutral-600">
              {isMissingStudent
                ? 'Hướng dẫn viên không thể xác định vị trí học sinh tại checkpoint điểm danh. Đội ngũ tại chỗ đang tìm kiếm quanh khu vực.'
                : 'Hướng dẫn viên đã ghi nhận và báo cáo sự cố qua ứng dụng hiện trường, kèm theo mô tả tình huống.'}
            </p>
          </Card>

          <Card>
            <p className="text-sm font-semibold text-neutral-900">Bằng chứng đính kèm</p>
            {evidence.length === 0 ? (
              <p className="mt-3 text-sm text-neutral-400">Chưa có ảnh/video nào được đính kèm cho sự cố này.</p>
            ) : (
              <div className="mt-3 grid grid-cols-3 gap-3">
                {evidence.map((m) => (
                  <div key={m.id} className="overflow-hidden rounded-lg border border-neutral-200">
                    <img src={m.thumb} alt={m.id} className="h-24 w-full object-cover" />
                    <p className="truncate px-2 py-1.5 text-[11px] text-neutral-500">{m.uploader}</p>
                  </div>
                ))}
              </div>
            )}
          </Card>

          <Card padded={false}>
            <div className="border-b border-neutral-100 p-5">
              <p className="text-sm font-semibold text-neutral-900">Dòng thời gian xử lý</p>
            </div>
            <div className="divide-y divide-neutral-100">
              {timeline.map((t, i) => (
                <div key={i} className="flex gap-3 px-5 py-3.5 text-sm">
                  <span className="w-14 shrink-0 font-medium text-neutral-500">{t.time}</span>
                  <span className="text-neutral-700">{t.label}</span>
                </div>
              ))}
              {timeline.length === 0 && <p className="px-5 py-4 text-sm text-neutral-400">Chưa có lịch sử xử lý.</p>}
            </div>
          </Card>
        </div>

        <div className="space-y-4">
          <Card>
            <p className="text-sm font-semibold text-neutral-900">Hành động</p>
            <div className="mt-3 flex flex-col gap-2">
              <Button icon={<CheckCircle2 size={14} />} disabled={incident.status !== 'RESOLVED' ? false : true}>
                Acknowledge (BR-45)
              </Button>
              <Button variant="outline" icon={<ShieldAlert size={14} />}>
                Escalate sự cố
              </Button>
              {!resolving ? (
                <Button variant="outline" icon={<AlertOctagon size={14} />} onClick={() => setResolving(true)}>
                  Resolve sự cố
                </Button>
              ) : null}
            </div>
          </Card>

          {resolving && (
            <Card>
              <p className="text-sm font-semibold text-neutral-900">Tóm tắt xử lý (bắt buộc)</p>
              <label className="mt-3 block">
                <span className="mb-1.5 block text-xs font-medium text-neutral-500">Resolution summary</span>
                <textarea
                  rows={4}
                  value={summary}
                  onChange={(e) => setSummary(e.target.value)}
                  className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none"
                  placeholder="Mô tả cách sự cố đã được xử lý, tình trạng hiện tại của học sinh/tour..."
                />
              </label>
              <p className="mt-2 text-xs text-neutral-400">Sự cố chỉ được đánh dấu RESOLVED khi có resolution summary (BR-46).</p>
              <div className="mt-4 flex gap-2">
                <Button disabled={!summary.trim()} onClick={() => navigate('/tour-manager/incidents')}>
                  Xác nhận đã xử lý
                </Button>
                <Button variant="ghost" onClick={() => setResolving(false)}>Huỷ</Button>
              </div>
            </Card>
          )}
        </div>
      </div>
    </DashboardLayout>
  )
}
