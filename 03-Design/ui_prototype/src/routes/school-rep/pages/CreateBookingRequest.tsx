import { useParams } from 'react-router-dom'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { publishedTourPackages } from '../data'

export default function CreateBookingRequest() {
  const { id } = useParams()
  const tour = publishedTourPackages.find((t) => t.id === id) ?? publishedTourPackages[0]

  return (
    <DashboardLayout roleLabel="Vũ Kim Ngân" roleSubLabel="School Representative" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Browse Tour Packages', to: '/school-rep/tours' },
          { label: tour.id, to: `/school-rep/tours/${tour.id}` },
          { label: 'Đặt tour' },
        ]}
        title="Tạo yêu cầu đặt tour"
        description={`Dành cho ${tour.name}`}
      />
      <Card className="max-w-2xl">
        <div className="grid gap-4 sm:grid-cols-2">
          <label className="block sm:col-span-2">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Gói tour</span>
            <input disabled value={tour.name} className="w-full rounded-xl border border-neutral-200 bg-neutral-50 px-4 py-2.5 text-sm text-neutral-500" />
          </label>
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Số học sinh dự kiến</span>
            <input type="number" min={1} className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" placeholder="Ví dụ: 84" />
          </label>
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Ngày tour dự kiến</span>
            <input type="date" className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none" />
          </label>
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Khối lớp mục tiêu</span>
            <select className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none">
              <option>Khối 1</option>
              <option>Khối 2</option>
              <option>Khối 3</option>
              <option>Khối 4</option>
              <option>Khối 5</option>
            </select>
          </label>
          <label className="block">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Người liên hệ</span>
            <input disabled value="Vũ Kim Ngân · 090 456 7890" className="w-full rounded-xl border border-neutral-200 bg-neutral-50 px-4 py-2.5 text-sm text-neutral-500" />
          </label>
          <label className="block sm:col-span-2">
            <span className="mb-1.5 block text-xs font-medium text-neutral-500">Yêu cầu đặc biệt</span>
            <textarea
              rows={4}
              className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none"
              placeholder="Ví dụ: có 3 học sinh dị ứng hải sản, cần bố trí xe có điều hòa tốt, hỗ trợ học sinh khuyết tật vận động..."
            />
          </label>
        </div>
        <p className="mt-3 text-xs text-neutral-400">
          Sau khi gửi, yêu cầu sẽ chuyển từ Draft sang Pending và được Sales Staff tiếp nhận tư vấn (BR-117).
        </p>
        <div className="mt-5 flex gap-2">
          <Button to="/school-rep/bookings">Gửi yêu cầu</Button>
          <Button variant="ghost" to={`/school-rep/tours/${tour.id}`}>Lưu nháp</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
