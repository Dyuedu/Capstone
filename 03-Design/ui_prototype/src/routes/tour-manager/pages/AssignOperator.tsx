import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { UserCheck } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { contracts, operatorStaff } from '../data'

export default function AssignOperator() {
  const { id } = useParams()
  const navigate = useNavigate()
  const contract = contracts.find((c) => c.id === id) ?? contracts[0]
  const [selected, setSelected] = useState(operatorStaff[0].id)

  return (
    <DashboardLayout roleLabel="Phạm Quang Huy" roleSubLabel="Tour Manager" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Pending Contracts', to: '/tour-manager/contracts' },
          { label: contract.id, to: `/tour-manager/contracts/${contract.id}` },
          { label: 'Phân công Operator' },
        ]}
        title="Phân công Tour Operator Staff"
        description={`Tour ${contract.tour} · ${contract.school} vừa được xác nhận `}
        actions={<StatusPill status="CONFIRMED" />}
      />
      <Card className="max-w-2xl">
        <p className="text-sm font-semibold text-neutral-900">Chọn nhân viên vận hành phụ trách</p>
        <div className="mt-3 space-y-2">
          {operatorStaff.map((op) => (
            <label
              key={op.id}
              className={`flex cursor-pointer items-center justify-between rounded-xl border px-4 py-3 text-sm transition-colors ${
                selected === op.id ? 'border-neutral-950 bg-neutral-50' : 'border-neutral-200 hover:bg-neutral-50'
              }`}
            >
              <span className="flex items-center gap-3">
                <input
                  type="radio"
                  name="operator"
                  checked={selected === op.id}
                  onChange={() => setSelected(op.id)}
                  className="accent-neutral-950"
                />
                <span className="flex size-8 items-center justify-center rounded-full bg-neutral-100">
                  <UserCheck size={14} className="text-neutral-600" />
                </span>
                <span>
                  <span className="block font-medium text-neutral-900">{op.name}</span>
                  <span className="block text-xs text-neutral-400">{op.phone}</span>
                </span>
              </span>
              <span className="text-xs text-neutral-400">{op.activeTours} tour đang phụ trách</span>
            </label>
          ))}
        </div>
        <p className="mt-4 text-xs text-neutral-400">
          Nhân viên được chọn sẽ lập kế hoạch vận hành (Operation Plan) và trình Tour Manager duyệt trước ngày khởi hành.
        </p>
        <div className="mt-5 flex gap-2">
          <Button onClick={() => navigate('/tour-manager')}>Xác nhận phân công</Button>
          <Button to={`/tour-manager/contracts/${contract.id}/confirm`} variant="ghost">Quay lại</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
