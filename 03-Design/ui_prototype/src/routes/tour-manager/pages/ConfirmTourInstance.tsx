import { useNavigate, useParams } from 'react-router-dom'
import { CheckCircle2 } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { contracts } from '../data'

const CHECKS = [
  'Đề xuất/báo giá đã được nhà trường chấp nhận',
  'Hợp đồng đã được Tour Manager duyệt',
  'Số lượng học sinh đăng ký đã khớp với hợp đồng',
  'Điều kiện tiên quyết khác (thanh toán đặt cọc, hồ sơ HS) đã đầy đủ',
]

export default function ConfirmTourInstance() {
  const { id } = useParams()
  const navigate = useNavigate()
  const contract = contracts.find((c) => c.id === id) ?? contracts[0]

  return (
    <DashboardLayout roleLabel="Phạm Quang Huy" roleSubLabel="Tour Manager" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Pending Contracts', to: '/tour-manager/contracts' },
          { label: contract.id, to: `/tour-manager/contracts/${contract.id}` },
          { label: 'Xác nhận Tour' },
        ]}
        title="Xác nhận Tour chính thức"
        description={`${contract.school} · ${contract.tour} · ${contract.students} học sinh`}
      />
      <Card className="max-w-2xl">
        <p className="text-sm font-semibold text-neutral-900">Checklist xác nhận (BR-13)</p>
        <div className="mt-4 space-y-3">
          {CHECKS.map((c) => (
            <div key={c} className="flex items-center gap-2.5 rounded-lg bg-emerald-50/60 px-3.5 py-2.5 text-sm text-neutral-700">
              <CheckCircle2 size={16} className="shrink-0 text-emerald-500" />
              {c}
            </div>
          ))}
        </div>
        <p className="mt-4 text-xs text-neutral-400">
          Sau khi xác nhận, TourInstance sẽ chuyển trạng thái CONFIRMED và bạn có thể phân công Tour Operator Staff phụ trách vận hành.
        </p>
        <div className="mt-5 flex gap-2">
          <Button onClick={() => navigate(`/tour-manager/contracts/${contract.id}/assign-operator`)}>
            Xác nhận Tour chính thức
          </Button>
          <Button to={`/tour-manager/contracts/${contract.id}`} variant="ghost">Quay lại</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
