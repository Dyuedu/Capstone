import { Trash2 } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import EmptyState from '../../../shared/components/EmptyState'
import { navGroups } from '../nav'
import { erasureRequests } from '../data'

export default function ErasureRequests() {
  return (
    <DashboardLayout roleLabel="Admin System" roleSubLabel="Administrator" navGroups={navGroups}>
      <PageHeader
        eyebrow="Administrator"
        title="Erasure Requests"
        description="Yêu cầu xoá dữ liệu cá nhân từ phụ huynh. Chỉ xoá tài khoản phụ huynh và liên kết — không xoá roster của trường (BR-70)."
      />

      {erasureRequests.length === 0 ? (
        <EmptyState icon={Trash2} title="Không có yêu cầu nào" description="Hiện chưa có yêu cầu xoá dữ liệu nào đang chờ xử lý." />
      ) : (
        <div className="space-y-4">
          {erasureRequests.map((r) => (
            <Card key={r.id} className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <p className="text-sm font-medium text-neutral-900">{r.parentName} <span className="text-neutral-400">· {r.parentEmail}</span></p>
                <p className="mt-1 text-xs text-neutral-500">Học sinh liên kết: {r.studentName}</p>
                <p className="mt-1 text-xs text-neutral-400">{r.note}</p>
                <p className="mt-1 text-xs text-neutral-400">Yêu cầu ngày {r.requestedAt}</p>
              </div>
              <div className="flex shrink-0 items-center gap-2">
                <StatusPill status={r.status} />
                {r.status === 'PENDING' && (
                  <>
                    <Button size="sm">Duyệt</Button>
                    <Button size="sm" variant="outline">Từ chối</Button>
                  </>
                )}
              </div>
            </Card>
          ))}
        </div>
      )}
    </DashboardLayout>
  )
}
