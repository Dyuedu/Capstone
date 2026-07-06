import { useParams } from 'react-router-dom'
import { KeyRound, Lock, ScrollText, Unlock } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import EmptyState from '../../../shared/components/EmptyState'
import { navGroups } from '../nav'
import { accounts, allAuditLogs } from '../data'

export default function AccountDetail() {
  const { id } = useParams()
  const account = accounts.find((a) => a.id === id) ?? accounts[0]
  const trail = allAuditLogs.filter((l) => l.actor === account.name)

  return (
    <DashboardLayout roleLabel="Admin System" roleSubLabel="Administrator" navGroups={navGroups}>
      <PageHeader
        crumbs={[{ label: 'Account Management', to: '/admin/accounts' }, { label: account.id }]}
        title={account.name}
        description={`${account.email} · ${account.role.replaceAll('_', ' ')}`}
        actions={<StatusPill status={account.status} />}
      />

      <div className="grid gap-5 lg:grid-cols-[1fr_1fr]">
        <Card>
          <p className="text-sm font-semibold text-neutral-900">Thông tin tài khoản</p>
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            <label className="block">
              <span className="mb-1.5 block text-xs font-medium text-neutral-500">Họ và tên</span>
              <input defaultValue={account.name} className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
            </label>
            <label className="block">
              <span className="mb-1.5 block text-xs font-medium text-neutral-500">Vai trò</span>
              <select defaultValue={account.role} className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none">
                <option>ADMIN</option>
                <option>SALES_STAFF</option>
                <option>SCHOOL_REP</option>
                <option>TOUR_MANAGER</option>
                <option>TOUR_OPERATOR</option>
                <option>TOUR_GUIDE</option>
                <option>TEACHER</option>
                <option>PARENT</option>
                <option>OBSERVER</option>
              </select>
            </label>
            <label className="block sm:col-span-2">
              <span className="mb-1.5 block text-xs font-medium text-neutral-500">Email</span>
              <input disabled defaultValue={account.email} className="w-full rounded-xl border border-neutral-200 bg-neutral-50 px-4 py-2.5 text-sm text-neutral-500" />
            </label>
          </div>
          <div className="mt-5 flex flex-wrap gap-2">
            <Button size="sm">Lưu thay đổi</Button>
            {account.status === 'ACTIVE' ? (
              <Button size="sm" variant="outline" icon={<Lock size={13} />}>Khoá tài khoản</Button>
            ) : (
              <Button size="sm" variant="outline" icon={<Unlock size={13} />}>Kích hoạt lại</Button>
            )}
            <Button size="sm" variant="ghost" icon={<KeyRound size={13} />}>Reset mật khẩu</Button>
          </div>
        </Card>

        <Card padded={false}>
          <div className="flex items-center gap-2 border-b border-neutral-100 p-5">
            <ScrollText size={14} className="text-neutral-400" />
            <p className="text-sm font-semibold text-neutral-900">Audit trail</p>
          </div>
          {trail.length === 0 ? (
            <div className="p-5">
              <EmptyState icon={ScrollText} title="Chưa có hoạt động" description="Tài khoản này chưa có thao tác nào được ghi nhận." />
            </div>
          ) : (
            <div className="divide-y divide-neutral-100">
              {trail.map((l) => (
                <div key={l.id} className="flex items-center justify-between px-5 py-3.5 text-sm">
                  <span className="text-neutral-700">{l.action} · {l.entity}</span>
                  <span className="text-xs text-neutral-400">{l.time}</span>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </DashboardLayout>
  )
}
