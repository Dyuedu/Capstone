import { Download, Lock } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import FilterBar, { FilterSelect } from '../../../shared/components/FilterBar'
import DataTable, { type Column } from '../../../shared/components/DataTable'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { allAuditLogs } from '../data'

type LogRow = (typeof allAuditLogs)[number]

export default function AuditLogs() {
  const columns: Column<LogRow>[] = [
    { key: 'id', header: 'Mã log', render: (l) => <span className="font-medium text-neutral-900">{l.id}</span> },
    { key: 'actor', header: 'Người thực hiện', render: (l) => l.actor },
    { key: 'action', header: 'Hành động', render: (l) => l.action },
    { key: 'entity', header: 'Đối tượng', render: (l) => l.entity },
    { key: 'time', header: 'Thời gian', render: (l) => l.time },
  ]

  return (
    <DashboardLayout roleLabel="Admin System" roleSubLabel="Administrator" navGroups={navGroups}>
      <PageHeader
        eyebrow="Administrator"
        title="Audit Logs"
        description="Toàn bộ lịch sử thao tác trong hệ thống."
        actions={<Button size="sm" variant="outline" icon={<Download size={13} />}>Export CSV</Button>}
      />
      <FilterBar placeholder="Tìm theo người thực hiện, đối tượng...">
        <FilterSelect label="Hành động" options={['CREATE', 'UPDATE', 'DELETE', 'LOGIN', 'APPROVE', 'SUSPEND']} />
        <FilterSelect label="Khoảng thời gian" options={['7 ngày qua', '30 ngày qua', 'Tất cả']} />
      </FilterBar>
      <DataTable columns={columns} rows={allAuditLogs} />
      <p className="mt-3 flex items-center gap-1.5 text-xs text-neutral-400">
        <Lock size={12} /> Audit logs chỉ đọc — không thể chỉnh sửa hoặc xoá (BR-66).
      </p>
    </DashboardLayout>
  )
}
