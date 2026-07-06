import { Plus, Trash2, Edit2 } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import FilterBar from '../../../shared/components/FilterBar'
import DataTable, { type Column } from '../../../shared/components/DataTable'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { tourPackages } from '../../../shared/data/mockData'

type TourPackage = (typeof tourPackages)[number]

export default function TourPackageManagement() {
  const columns: Column<TourPackage>[] = [
    { key: 'id', header: 'Mã tour', render: (p) => <span className="font-medium text-neutral-900">{p.id}</span> },
    { key: 'name', header: 'Tên tour', render: (p) => <span className="line-clamp-1 max-w-[260px]">{p.name}</span> },
    { key: 'destination', header: 'Điểm đến', render: (p) => p.destination },
    { key: 'grade', header: 'Khối lớp', render: (p) => p.grade },
    { key: 'days', header: 'Số ngày', render: (p) => p.days },
    { key: 'price', header: 'Giá', render: (p) => p.price },
    {
      key: 'actions',
      header: '',
      render: () => (
        <div className="flex justify-end gap-1.5">
          <button className="flex size-7 items-center justify-center rounded-full text-neutral-400 hover:bg-neutral-100 hover:text-neutral-700">
            <Edit2 size={13} />
          </button>
          <button className="flex size-7 items-center justify-center rounded-full text-neutral-400 hover:bg-red-50 hover:text-red-500">
            <Trash2 size={13} />
          </button>
        </div>
      ),
      className: 'text-right',
    },
  ]

  return (
    <DashboardLayout roleLabel="Lê Văn Sơn" roleSubLabel="Tour Operator Staff" navGroups={navGroups}>
      <PageHeader
        eyebrow="Tour Operator Staff"
        title="Tour Package Management"
        description="Quản lý danh sách gói tour hiển thị công khai."
        actions={<Button icon={<Plus size={14} />}>Thêm gói tour</Button>}
      />
      <FilterBar placeholder="Tìm theo tên tour, điểm đến..." />
      <DataTable columns={columns} rows={tourPackages} />
    </DashboardLayout>
  )
}
