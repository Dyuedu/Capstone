import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'

export default function RegisterTracker() {
  return (
    <DashboardLayout roleLabel="Lê Văn Sơn" roleSubLabel="Tour Operator Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[{ label: 'Tracker Device Registry', to: '/tour-operator/trackers' }, { label: 'Đăng ký thiết bị' }]}
        title="Đăng ký Thiết bị Tracker mới"
      />
      <Card className="max-w-xl">
        <div className="grid gap-4 sm:grid-cols-2">
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Device code</span>
            <input placeholder="VTK-A032" className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
          </label>
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Loại thiết bị</span>
            <select className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none">
              <option>Tracker gắn xe</option>
              <option>Tracker cá nhân</option>
            </select>
          </label>
          <label className="block sm:col-span-2">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Trạng thái ban đầu</span>
            <select className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none">
              <option>AVAILABLE</option>
              <option>MAINTENANCE</option>
            </select>
          </label>
        </div>
        <p className="mt-3 text-xs text-neutral-400">Mỗi thiết bị chỉ được gán cho một mục tiêu tại một thời điểm (BR-34, BR-35).</p>
        <div className="mt-5 flex gap-2">
          <Button to="/tour-operator/trackers">Đăng ký thiết bị</Button>
          <Button to="/tour-operator/trackers" variant="ghost">Huỷ</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
