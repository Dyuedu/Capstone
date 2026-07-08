import { useNavigate } from 'react-router-dom'
import { FileCheck2 } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import FilterBar, { FilterSelect } from '../../../shared/components/FilterBar'
import DataTable, { type Column } from '../../../shared/components/DataTable'
import StatusPill from '../../../shared/components/StatusPill'
import EmptyState from '../../../shared/components/EmptyState'
import { navGroups } from '../nav'
import { contracts } from '../data'

type Contract = (typeof contracts)[number]

export default function PendingContracts() {
  const navigate = useNavigate()
  const pending = contracts.filter((c) => c.status === 'CONTRACT_UPLOADED')

  const columns: Column<Contract>[] = [
    { key: 'id', header: 'Mã hợp đồng', render: (c) => <span className="font-medium text-neutral-900">{c.id}</span> },
    { key: 'school', header: 'Trường', render: (c) => c.school },
    { key: 'tour', header: 'Gói tour', render: (c) => <span className="line-clamp-1 max-w-[220px]">{c.tour}</span> },
    { key: 'students', header: 'Số HS', render: (c) => c.students },
    { key: 'uploadedBy', header: 'Người upload', render: (c) => c.uploadedBy },
    { key: 'uploadedAt', header: 'Ngày upload', render: (c) => c.uploadedAt },
    { key: 'status', header: 'Trạng thái', render: (c) => <StatusPill status={c.status} /> },
  ]

  return (
    <DashboardLayout roleLabel="Phạm Quang Huy" roleSubLabel="Tour Manager" navGroups={navGroups}>
      <PageHeader
        eyebrow="Tour Manager"
        title="Pending Contracts"
        description="Danh sách hợp đồng đã upload, đang chờ Tour Manager duyệt (BR-12)."
      />
      <FilterBar placeholder="Tìm theo mã hợp đồng, tên trường...">
        <FilterSelect label="Trạng thái" options={['CONTRACT_UPLOADED']} />
        <FilterSelect label="Sắp xếp: Mới nhất" options={['Cũ nhất']} />
      </FilterBar>
      {pending.length === 0 ? (
        <EmptyState
          icon={FileCheck2}
          title="Không có hợp đồng nào chờ duyệt"
          description="Tất cả hợp đồng đã được xử lý. Hợp đồng mới upload từ Sales Staff sẽ xuất hiện tại đây."
        />
      ) : (
        <DataTable columns={columns} rows={pending} onRowClick={(c) => navigate(`/tour-manager/contracts/${c.id}`)} />
      )}
    </DashboardLayout>
  )
}
