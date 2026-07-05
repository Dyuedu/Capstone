import { UserPlus } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import FilterBar, { FilterSelect } from '../../../shared/components/FilterBar'
import DataTable, { type Column } from '../../../shared/components/DataTable'
import StatusPill from '../../../shared/components/StatusPill'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { accounts } from '../data'

type Account = (typeof accounts)[number]

export default function AccountManagement() {
  const navigate = useNavigate()

  const columns: Column<Account>[] = [
    { key: 'id', header: 'Mã tài khoản', render: (a) => <span className="font-medium text-neutral-900">{a.id}</span> },
    { key: 'name', header: 'Họ tên', render: (a) => a.name },
    { key: 'email', header: 'Email', render: (a) => <span className="text-neutral-500">{a.email}</span> },
    { key: 'role', header: 'Vai trò', render: (a) => a.role.replaceAll('_', ' ') },
    { key: 'status', header: 'Trạng thái', render: (a) => <StatusPill status={a.status} /> },
  ]

  return (
    <DashboardLayout roleLabel="Admin System" roleSubLabel="Administrator" navGroups={navGroups}>
      <PageHeader
        eyebrow="Administrator"
        title="Account Management"
        description="Danh sách toàn bộ tài khoản trong hệ thống, thuộc mọi vai trò."
        actions={
          <Button icon={<UserPlus size={15} />} size="sm">
            Tạo tài khoản
          </Button>
        }
      />
      <FilterBar placeholder="Tìm theo tên, email, mã tài khoản...">
        <FilterSelect
          label="Vai trò"
          options={[
            'ADMIN',
            'SALES_STAFF',
            'SCHOOL_REP',
            'TOUR_MANAGER',
            'TOUR_OPERATOR',
            'TOUR_GUIDE',
            'TEACHER',
            'PARENT',
            'OBSERVER',
          ]}
        />
        <FilterSelect label="Trạng thái" options={['ACTIVE', 'INACTIVE', 'SUSPENDED']} />
      </FilterBar>
      <DataTable columns={columns} rows={accounts} onRowClick={(a) => navigate(`/admin/accounts/${a.id}`)} />
    </DashboardLayout>
  )
}
