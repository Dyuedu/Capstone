import { UserCircle2 } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'

export default function Profile() {
  return (
    <DashboardLayout roleLabel="Trần Minh Hải" roleSubLabel="Sales Staff" navGroups={navGroups}>
      <PageHeader eyebrow="Tài khoản" title="Hồ sơ cá nhân" />
      <Card className="max-w-xl">
        <div className="flex items-center gap-4">
          <span className="flex size-16 items-center justify-center rounded-full bg-neutral-100 text-neutral-500">
            <UserCircle2 size={30} />
          </span>
          <div>
            <p className="text-base font-semibold text-neutral-900">Trần Minh Hải</p>
            <p className="text-sm text-neutral-400">Sales Staff · hai.tran@ventourkids.vn</p>
          </div>
        </div>
        <div className="mt-6 grid gap-4 border-t border-neutral-100 pt-5 sm:grid-cols-2">
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Họ và tên</span>
            <input defaultValue="Trần Minh Hải" className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
          </label>
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Số điện thoại</span>
            <input defaultValue="090 123 4567" className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
          </label>
          <label className="block sm:col-span-2">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Email</span>
            <input defaultValue="hai.tran@ventourkids.vn" disabled className="w-full rounded-xl border border-neutral-200 bg-neutral-50 px-4 py-2.5 text-sm text-neutral-500" />
          </label>
        </div>
        <Button className="mt-5">Lưu thay đổi</Button>
      </Card>
    </DashboardLayout>
  )
}
