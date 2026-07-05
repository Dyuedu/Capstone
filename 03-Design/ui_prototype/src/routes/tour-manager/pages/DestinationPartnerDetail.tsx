import { useParams } from 'react-router-dom'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { destinationPartners } from '../data'

export default function DestinationPartnerDetail() {
  const { id } = useParams()
  const isNew = id === 'new'
  const partner = destinationPartners.find((p) => p.id === id) ?? destinationPartners[0]

  return (
    <DashboardLayout roleLabel="Phạm Quang Huy" roleSubLabel="Tour Manager" navGroups={navGroups}>
      <PageHeader
        crumbs={[{ label: 'Destination Partners', to: '/tour-manager/destination-partners' }, { label: isNew ? 'Thêm mới' : partner.id }]}
        title={isNew ? 'Thêm Đối tác Điểm đến' : partner.name}
        actions={!isNew ? <StatusPill status={partner.status} /> : undefined}
      />
      <Card className="max-w-2xl">
        <p className="text-sm font-semibold text-neutral-900">Thông tin đối tác</p>
        <div className="mt-4 grid gap-4">
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Tên đối tác / điểm đến</span>
            <input defaultValue={isNew ? '' : partner.name} className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
          </label>
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Địa điểm</span>
            <input defaultValue={isNew ? '' : partner.location} className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
          </label>
          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block">
              <span className="mb-1.5 block text-xs font-medium text-neutral-500">Người liên hệ</span>
              <input defaultValue={isNew ? '' : partner.contact} className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
            </label>
            <label className="block">
              <span className="mb-1.5 block text-xs font-medium text-neutral-500">Email</span>
              <input defaultValue={isNew ? '' : partner.email} className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
            </label>
          </div>
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Trạng thái</span>
            <select defaultValue={isNew ? 'ACTIVE' : partner.status} className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none">
              <option>ACTIVE</option>
              <option>INACTIVE</option>
            </select>
          </label>
        </div>
        <div className="mt-5 flex gap-2">
          <Button to="/tour-manager/destination-partners">{isNew ? 'Lưu đối tác' : 'Lưu thay đổi'}</Button>
          <Button to="/tour-manager/destination-partners" variant="ghost">Huỷ</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
