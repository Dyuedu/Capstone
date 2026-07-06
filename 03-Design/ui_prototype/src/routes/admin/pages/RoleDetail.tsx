import { useParams } from 'react-router-dom'
import { Plus, Trash2 } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { roles, rolePermissions } from '../data'

export default function RoleDetail() {
  const { id } = useParams()
  const role = roles.find((r) => r.id === id) ?? roles[0]
  const permissions = rolePermissions[role.id] ?? []

  return (
    <DashboardLayout roleLabel="Admin System" roleSubLabel="Administrator" navGroups={navGroups}>
      <PageHeader
        crumbs={[{ label: 'Role & Permission', to: '/admin/roles' }, { label: role.name }]}
        title={role.name}
        description={role.description}
        actions={<Button size="sm" icon={<Plus size={13} />}>Thêm quyền</Button>}
      />
      <Card padded={false}>
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b border-neutral-200 bg-neutral-50/60">
              <th className="px-4 py-3 text-xs font-semibold uppercase tracking-wide text-neutral-400">Feature code</th>
              <th className="px-4 py-3 text-xs font-semibold uppercase tracking-wide text-neutral-400">Action</th>
              <th className="px-4 py-3 text-xs font-semibold uppercase tracking-wide text-neutral-400">Scope</th>
              <th className="px-4 py-3" />
            </tr>
          </thead>
          <tbody>
            {permissions.map((p) => (
              <tr key={p.id} className="border-b border-neutral-100 last:border-0">
                <td className="px-4 py-3.5 font-medium text-neutral-900">{p.featureCode}</td>
                <td className="px-4 py-3.5 text-neutral-600">{p.action}</td>
                <td className="px-4 py-3.5 text-neutral-500">{p.scope}</td>
                <td className="px-4 py-3.5 text-right">
                  <button className="flex size-7 items-center justify-center rounded-full text-neutral-400 hover:bg-red-50 hover:text-red-500">
                    <Trash2 size={13} />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
      <p className="mt-3 text-xs text-neutral-400">Thay đổi phân quyền có hiệu lực ngay lập tức. Chỉ Admin mới có thể chỉnh sửa (BR-71).</p>
    </DashboardLayout>
  )
}
