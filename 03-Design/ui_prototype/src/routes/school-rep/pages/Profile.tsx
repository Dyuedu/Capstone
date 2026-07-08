import { UserCircle2 } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { MY_SCHOOL } from '../data'

export default function Profile() {
  return (
    <DashboardLayout roleLabel="Vũ Kim Ngân" roleSubLabel="School Representative" navGroups={navGroups}>
      <PageHeader eyebrow="Tài khoản" title="Hồ sơ cá nhân" />
      <Card className="max-w-xl">
        <div className="flex items-center gap-4">
          <span className="flex size-16 items-center justify-center rounded-full bg-neutral-100 text-neutral-500">
            <UserCircle2 size={30} />
          </span>
          <div>
            <p className="text-base font-semibold text-neutral-900">Vũ Kim Ngân</p>
            <p className="text-sm text-neutral-400">School Representative · {MY_SCHOOL}</p>
          </div>
        </div>
        <div className="mt-6 grid gap-4 border-t border-neutral-100 pt-5 sm:grid-cols-2">
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Họ và tên</span>
            <input defaultValue="Vũ Kim Ngân" className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
          </label>
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Số điện thoại</span>
            <input defaultValue="090 456 7890" className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
          </label>
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Trường</span>
            <input disabled defaultValue={MY_SCHOOL} className="w-full rounded-xl border border-neutral-200 bg-neutral-50 px-4 py-2.5 text-sm text-neutral-500" />
          </label>
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Email</span>
            <input defaultValue="ngan.vu@school.edu.vn" disabled className="w-full rounded-xl border border-neutral-200 bg-neutral-50 px-4 py-2.5 text-sm text-neutral-500" />
          </label>
        </div>
        <Button className="mt-5">Lưu thay đổi</Button>
      </Card>
    </DashboardLayout>
  )
}
