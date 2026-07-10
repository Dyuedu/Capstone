import { useState } from 'react'
import { Check, ImageIcon, X } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import StatusPill from '../../../shared/components/StatusPill'
import Button from '../../../shared/components/Button'
import EmptyState from '../../../shared/components/EmptyState'
import { navGroups } from '../nav'
import { mediaQueue } from '../data'

export default function MediaReviewQueue() {
  const [rejecting, setRejecting] = useState<string | null>(null)
  const pending = mediaQueue.filter((m) => m.status === 'PENDING_REVIEW')

  return (
    <DashboardLayout roleLabel="Lê Văn Sơn" roleSubLabel="Tour Operator Staff" navGroups={navGroups}>
      <PageHeader
        eyebrow="Tour Operator Staff"
        title="Media Review Queue"
        description="Duyệt ảnh/video trước khi hiển thị cho phụ huynh (BR-58)."
      />

      {pending.length === 0 ? (
        <EmptyState icon={ImageIcon} title="Không có media chờ duyệt" description="Mọi ảnh/video đã được xử lý." />
      ) : (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {pending.map((m) => (
            <Card key={m.id} padded={false} className="overflow-hidden">
              <img src={m.thumb} alt="" className="h-[160px] w-full object-cover" />
              <div className="p-4">
                <div className="flex items-center justify-between">
                  <p className="text-sm font-medium text-neutral-900">{m.uploader}</p>
                  <StatusPill status={m.status} />
                </div>
                <p className="mt-1 text-xs text-neutral-400">{m.time} · {m.type === 'video' ? 'Video' : 'Ảnh'}</p>

                {rejecting === m.id ? (
                  <div className="mt-3 space-y-2">
                    <textarea
                      rows={2}
                      placeholder="Lý do từ chối..."
                      className="w-full rounded-lg border border-neutral-200 px-3 py-2 text-xs outline-none"
                    />
                    <div className="flex gap-2">
                      <Button size="sm" variant="danger" className="flex-1 justify-center">Xác nhận từ chối</Button>
                      <Button size="sm" variant="ghost" onClick={() => setRejecting(null)}>Huỷ</Button>
                    </div>
                  </div>
                ) : (
                  <div className="mt-3 flex gap-2">
                    <Button size="sm" icon={<Check size={13} />} className="flex-1 justify-center">Duyệt</Button>
                    <Button size="sm" variant="outline" icon={<X size={13} />} onClick={() => setRejecting(m.id)}>
                      Từ chối
                    </Button>
                  </div>
                )}
              </div>
            </Card>
          ))}
        </div>
      )}
    </DashboardLayout>
  )
}
