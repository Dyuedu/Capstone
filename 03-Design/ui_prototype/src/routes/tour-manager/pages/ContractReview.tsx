import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { CheckCircle2, FileText, XCircle } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { contracts } from '../data'

export default function ContractReview() {
  const { id } = useParams()
  const navigate = useNavigate()
  const contract = contracts.find((c) => c.id === id) ?? contracts[0]
  const [rejecting, setRejecting] = useState(false)
  const [reason, setReason] = useState('')

  return (
    <DashboardLayout roleLabel="Phạm Quang Huy" roleSubLabel="Tour Manager" navGroups={navGroups}>
      <PageHeader
        crumbs={[{ label: 'Pending Contracts', to: '/tour-manager/contracts' }, { label: contract.id }]}
        title={contract.school}
        description={`${contract.tour} · ${contract.students} học sinh`}
        actions={<StatusPill status={contract.status} />}
      />

      <div className="grid gap-6 lg:grid-cols-[1.4fr_1fr]">
        <Card padded={false}>
          <div className="flex items-center gap-3 border-b border-neutral-100 p-5">
            <span className="flex size-10 items-center justify-center rounded-full bg-neutral-100">
              <FileText size={16} className="text-neutral-600" />
            </span>
            <div>
              <p className="text-sm font-medium text-neutral-900">{contract.fileName}</p>
              <p className="text-xs text-neutral-400">{contract.fileSize} · upload bởi {contract.uploadedBy} ngày {contract.uploadedAt}</p>
            </div>
          </div>
          <div className="flex h-[420px] flex-col items-center justify-center gap-2 bg-neutral-50/60 text-neutral-300">
            <FileText size={48} strokeWidth={1.2} />
            <p className="text-sm text-neutral-400">Xem trước PDF hợp đồng (giả lập)</p>
          </div>
        </Card>

        <div className="space-y-4">
          <Card>
            <p className="text-sm font-semibold text-neutral-900">Kiểm tra điều kiện</p>
            <div className="mt-3 space-y-2 text-sm">
              <p className="flex items-center gap-2 text-neutral-700">
                <CheckCircle2 size={14} className="text-emerald-500" />
                Đề xuất đã được nhà trường chấp nhận
                {contract.proposalAccepted ? '' : ' (chưa xác nhận)'}
              </p>
              <p className="flex items-center gap-2 text-neutral-700">
                <CheckCircle2 size={14} className="text-emerald-500" />
                File hợp đồng hợp lệ, đầy đủ chữ ký
              </p>
            </div>
            <p className="mt-3 text-xs text-neutral-400">
              Chỉ Tour Manager mới có quyền duyệt hợp đồng (BR-12). Quyết định của bạn sẽ được ghi vào lịch sử booking {contract.bookingId}.
            </p>
          </Card>

          {!rejecting ? (
            <Card>
              <div className="flex flex-col gap-2">
                <Button onClick={() => navigate(`/tour-manager/contracts/${contract.id}/confirm`)}>Duyệt hợp đồng</Button>
                <Button variant="outline" onClick={() => setRejecting(true)}>Từ chối</Button>
              </div>
            </Card>
          ) : (
            <Card>
              <p className="flex items-center gap-2 text-sm font-semibold text-red-600">
                <XCircle size={15} /> Từ chối hợp đồng
              </p>
              <label className="mt-3 block">
                <span className="mb-1.5 block text-xs font-medium text-neutral-500">Lý do từ chối</span>
                <textarea
                  rows={4}
                  value={reason}
                  onChange={(e) => setReason(e.target.value)}
                  className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none"
                  placeholder="Ví dụ: thiếu trang chữ ký của đại diện nhà trường, cần upload lại bản đầy đủ."
                />
              </label>
              <div className="mt-4 flex gap-2">
                <Button variant="danger" onClick={() => navigate('/tour-manager/contracts')}>
                  Gửi từ chối cho Sales Staff
                </Button>
                <Button variant="ghost" onClick={() => setRejecting(false)}>Huỷ</Button>
              </div>
            </Card>
          )}
        </div>
      </div>
    </DashboardLayout>
  )
}
