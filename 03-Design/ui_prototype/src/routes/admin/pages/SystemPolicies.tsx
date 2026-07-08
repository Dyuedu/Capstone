import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'

export default function SystemPolicies() {
  return (
    <DashboardLayout roleLabel="Admin System" roleSubLabel="Administrator" navGroups={navGroups}>
      <PageHeader eyebrow="Administrator" title="System Policies" description="Chỉ Admin mới có quyền chỉnh sửa các cấu hình này (BR-71)." />

      <div className="grid gap-5 lg:grid-cols-2">
        <Card>
          <p className="text-sm font-semibold text-neutral-900">Tracking Policy</p>
          <div className="mt-4 space-y-4">
            <label className="flex items-center justify-between text-sm">
              <span className="text-neutral-600">Ưu tiên tracker gắn xe (vehicle-first)</span>
              <input type="checkbox" defaultChecked className="size-4 rounded border-neutral-300" />
            </label>
            <label className="block">
              <span className="mb-1.5 block text-xs font-medium text-neutral-500">Ngưỡng cần tracker cá nhân (số HS/xe)</span>
              <input defaultValue={30} className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
            </label>
          </div>
        </Card>

        <Card>
          <p className="text-sm font-semibold text-neutral-900">AI Boundary</p>
          <div className="mt-4 space-y-4">
            <label className="block">
              <span className="mb-1.5 block text-xs font-medium text-neutral-500">Nguồn dữ liệu được phép</span>
              <input defaultValue="Trang công khai, FAQ" className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
            </label>
            <label className="flex items-center justify-between text-sm">
              <span className="text-neutral-600">Tự động gợi ý chuyển sang nhân viên kinh doanh</span>
              <input type="checkbox" defaultChecked className="size-4 rounded border-neutral-300" />
            </label>
          </div>
        </Card>

        <Card>
          <p className="text-sm font-semibold text-neutral-900">Media Policy</p>
          <div className="mt-4 space-y-2 text-sm text-neutral-600">
            <p className="mb-1 text-xs font-medium text-neutral-500">Vai trò cần kiểm duyệt trước khi hiển thị</p>
            {['Teacher', 'Tour Guide', 'Parent (đi cùng)'].map((r) => (
              <label key={r} className="flex items-center gap-2">
                <input type="checkbox" defaultChecked className="size-4 rounded border-neutral-300" />
                {r}
              </label>
            ))}
          </div>
        </Card>

        <Card>
          <p className="text-sm font-semibold text-neutral-900">Session Timeout (BR-109)</p>
          <label className="mt-4 block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Thời gian hết phiên (phút)</span>
            <input defaultValue={30} className="w-full max-w-[160px] rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
          </label>
        </Card>
      </div>

      <Button className="mt-5">Lưu cấu hình</Button>
    </DashboardLayout>
  )
}
