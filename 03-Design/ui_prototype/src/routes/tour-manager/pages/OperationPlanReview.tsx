import { useNavigate } from 'react-router-dom'
import { ListChecks } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import FilterBar, { FilterSelect } from '../../../shared/components/FilterBar'
import DataTable, { type Column } from '../../../shared/components/DataTable'
import StatusPill from '../../../shared/components/StatusPill'
import EmptyState from '../../../shared/components/EmptyState'
import { navGroups } from '../nav'
import { operationPlans } from '../data'

type Plan = (typeof operationPlans)[number]

export default function OperationPlanReview() {
  const navigate = useNavigate()
  const pending = operationPlans.filter((p) => p.status === 'SUBMITTED')

  const columns: Column<Plan>[] = [
    { key: 'id', header: 'Mã kế hoạch', render: (p) => <span className="font-medium text-neutral-900">{p.id}</span> },
    { key: 'school', header: 'Trường', render: (p) => p.school },
    { key: 'tour', header: 'Gói tour', render: (p) => <span className="line-clamp-1 max-w-[220px]">{p.tour}</span> },
    { key: 'students', header: 'Số HS', render: (p) => p.students },
    { key: 'submittedBy', header: 'Người nộp', render: (p) => p.submittedBy },
    { key: 'submittedAt', header: 'Ngày nộp', render: (p) => p.submittedAt },
    { key: 'status', header: 'Trạng thái', render: (p) => <StatusPill status={p.status} /> },
  ]

  return (
    <DashboardLayout roleLabel="Phạm Quang Huy" roleSubLabel="Tour Manager" navGroups={navGroups}>
      <PageHeader
        eyebrow="Tour Manager"
        title="Operation Plan Review"
        description="Kế hoạch vận hành do Tour Operator Staff nộp, chờ Tour Manager duyệt trước khi khóa (BR-37)."
      />
      <FilterBar placeholder="Tìm theo mã kế hoạch, tên trường...">
        <FilterSelect label="Trạng thái" options={['SUBMITTED', 'APPROVED', 'REVISION_REQUESTED']} />
      </FilterBar>
      {pending.length === 0 ? (
        <EmptyState icon={ListChecks} title="Không có kế hoạch nào chờ duyệt" description="Kế hoạch mới nộp từ Tour Operator Staff sẽ xuất hiện tại đây." />
      ) : (
        <DataTable columns={columns} rows={pending} onRowClick={(p) => navigate(`/tour-manager/plans/${p.id}`)} />
      )}
    </DashboardLayout>
  )
}
