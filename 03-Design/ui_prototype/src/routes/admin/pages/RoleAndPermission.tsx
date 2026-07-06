import { useNavigate } from 'react-router-dom'
import { ShieldCheck } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import { navGroups } from '../nav'
import { roles } from '../data'

export default function RoleAndPermission() {
  const navigate = useNavigate()

  return (
    <DashboardLayout roleLabel="Admin System" roleSubLabel="Administrator" navGroups={navGroups}>
      <PageHeader
        eyebrow="Administrator"
        title="Role & Permission"
        description="Danh sách các vai trò trong hệ thống và số lượng quyền tương ứng."
      />
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {roles.map((r) => (
          <Card
            key={r.id}
            onClick={() => navigate(`/admin/roles/${r.id}`)}
            className="cursor-pointer transition-transform hover:-translate-y-1"
          >
            <span className="flex size-9 items-center justify-center rounded-full bg-neutral-100 text-neutral-600">
              <ShieldCheck size={16} />
            </span>
            <p className="mt-3 text-sm font-semibold text-neutral-950">{r.name}</p>
            <p className="mt-1 text-xs leading-5 text-neutral-500">{r.description}</p>
            <div className="mt-4 flex items-center justify-between border-t border-neutral-100 pt-3 text-xs text-neutral-400">
              <span>{r.accountCount} tài khoản</span>
              <span>{r.permissionCount} quyền</span>
            </div>
          </Card>
        ))}
      </div>
    </DashboardLayout>
  )
}
