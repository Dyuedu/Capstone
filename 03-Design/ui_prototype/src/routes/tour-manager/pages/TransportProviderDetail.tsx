import { useParams } from 'react-router-dom'
import { Truck } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import EmptyState from '../../../shared/components/EmptyState'
import { navGroups } from '../nav'
import { transportProviders, vehicles } from '../data'

export default function TransportProviderDetail() {
  const { id } = useParams()
  const isNew = id === 'new'
  const provider = transportProviders.find((p) => p.id === id) ?? transportProviders[0]
  const providerVehicles = vehicles.filter((v) => v.provider === provider.name)

  return (
    <DashboardLayout roleLabel="Phạm Quang Huy" roleSubLabel="Tour Manager" navGroups={navGroups}>
      <PageHeader
        crumbs={[{ label: 'Transport Providers', to: '/tour-manager/transport-providers' }, { label: isNew ? 'Thêm mới' : provider.id }]}
        title={isNew ? 'Thêm Nhà cung cấp Vận chuyển' : provider.name}
        actions={!isNew ? <StatusPill status={provider.status} /> : undefined}
      />

      <div className="grid gap-6 lg:grid-cols-[1fr_1fr]">
        <Card>
          <p className="text-sm font-semibold text-neutral-900">Thông tin nhà cung cấp</p>
          <div className="mt-4 grid gap-4">
            <label className="block">
              <span className="mb-1.5 block text-xs font-medium text-neutral-500">Tên nhà cung cấp</span>
              <input defaultValue={isNew ? '' : provider.name} className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" placeholder="Công ty Vận tải ABC" />
            </label>
            <label className="block">
              <span className="mb-1.5 block text-xs font-medium text-neutral-500">Người liên hệ</span>
              <input defaultValue={isNew ? '' : provider.contact} className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
            </label>
            <div className="grid gap-4 sm:grid-cols-2">
              <label className="block">
                <span className="mb-1.5 block text-xs font-medium text-neutral-500">Điện thoại</span>
                <input defaultValue={isNew ? '' : provider.phone} className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
              </label>
              <label className="block">
                <span className="mb-1.5 block text-xs font-medium text-neutral-500">Email</span>
                <input defaultValue={isNew ? '' : provider.email} className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
              </label>
            </div>
            <label className="block">
              <span className="mb-1.5 block text-xs font-medium text-neutral-500">Địa chỉ</span>
              <textarea defaultValue={isNew ? '' : provider.address} rows={2} className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
            </label>
            <label className="block">
              <span className="mb-1.5 block text-xs font-medium text-neutral-500">Trạng thái</span>
              <select defaultValue={isNew ? 'ACTIVE' : provider.status} className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none">
                <option>ACTIVE</option>
                <option>INACTIVE</option>
              </select>
            </label>
          </div>
          <div className="mt-5 flex gap-2">
            <Button to="/tour-manager/transport-providers">{isNew ? 'Lưu nhà cung cấp' : 'Lưu thay đổi'}</Button>
            <Button to="/tour-manager/transport-providers" variant="ghost">Huỷ</Button>
          </div>
        </Card>

        <Card padded={false}>
          <div className="border-b border-neutral-100 p-5">
            <p className="text-sm font-semibold text-neutral-900">Danh sách xe</p>
          </div>
          {providerVehicles.length === 0 ? (
            <div className="p-5">
              <EmptyState icon={Truck} title="Chưa có xe nào" description="Nhà cung cấp này chưa đăng ký phương tiện nào trong hệ thống." />
            </div>
          ) : (
            <div className="divide-y divide-neutral-100">
              {providerVehicles.map((v) => (
                <div key={v.id} className="flex items-center justify-between px-5 py-4">
                  <div>
                    <p className="text-sm font-medium text-neutral-900">{v.plate}</p>
                    <p className="mt-0.5 text-xs text-neutral-400">{v.type} · {v.capacity} chỗ</p>
                  </div>
                  <StatusPill status={v.status} />
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </DashboardLayout>
  )
}
