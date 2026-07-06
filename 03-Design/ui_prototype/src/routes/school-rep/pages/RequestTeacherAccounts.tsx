import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { teacherAccountRequests } from '../data'

export default function RequestTeacherAccounts() {
  return (
    <DashboardLayout roleLabel="Vũ Kim Ngân" roleSubLabel="School Representative" navGroups={navGroups}>
      <PageHeader
        eyebrow="Tour & Booking"
        title="Request Teacher Accounts"
        description="Yêu cầu cấp tài khoản cho giáo viên đi kèm tour để theo dõi học sinh."
      />

      <div className="grid gap-6 lg:grid-cols-[1fr_1.2fr]">
        <Card className="h-fit">
          <p className="text-sm font-semibold text-neutral-900">Tạo yêu cầu mới</p>
          <div className="mt-4 space-y-4">
            <label className="block">
              <span className="mb-1.5 block text-xs font-medium text-neutral-500">Họ và tên giáo viên</span>
              <input className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" placeholder="Nguyễn Thị Hạnh" />
            </label>
            <label className="block">
              <span className="mb-1.5 block text-xs font-medium text-neutral-500">Email</span>
              <input type="email" className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" placeholder="ten.giaovien@nguyentrai.edu.vn" />
            </label>
            <label className="block">
              <span className="mb-1.5 block text-xs font-medium text-neutral-500">Lớp phụ trách</span>
              <input className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" placeholder="5A1" />
            </label>
          </div>
          <Button className="mt-5">Gửi yêu cầu</Button>
        </Card>

        <Card padded={false}>
          <div className="border-b border-neutral-100 p-5">
            <p className="text-sm font-semibold text-neutral-900">Đã yêu cầu</p>
          </div>
          <div className="divide-y divide-neutral-100">
            {teacherAccountRequests.map((r) => (
              <div key={r.id} className="flex items-center justify-between px-5 py-3.5 text-sm">
                <div>
                  <p className="font-medium text-neutral-900">{r.name}</p>
                  <p className="text-xs text-neutral-400">{r.email} · Lớp {r.class} · Yêu cầu {r.requestedAt}</p>
                </div>
                <StatusPill status={r.status} />
              </div>
            ))}
          </div>
        </Card>
      </div>
    </DashboardLayout>
  )
}
