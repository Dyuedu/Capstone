import { useParams } from 'react-router-dom'
import { GripVertical, MapPin, Plus } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import EmptyState from '../../../shared/components/EmptyState'
import { navGroups } from '../nav'
import { tourInstances, itineraryByTour } from '../data'

const TYPE_LABEL: Record<string, string> = {
  DEPARTURE: 'Khởi hành',
  ACTIVITY: 'Hoạt động',
  MEAL: 'Ăn uống',
  REST: 'Nghỉ chân',
  RETURN: 'Kết thúc',
}

export default function PrepareItinerary() {
  const { id } = useParams()
  const tour = tourInstances.find((t) => t.id === id) ?? tourInstances[0]
  const checkpoints = itineraryByTour[tour.id] ?? []

  return (
    <DashboardLayout roleLabel="Lê Văn Sơn" roleSubLabel="Tour Operator Staff" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Tour được phân công', to: '/tour-operator/tours' },
          { label: tour.id, to: `/tour-operator/tours/${tour.id}` },
          { label: 'Kế hoạch vận hành', to: `/tour-operator/tours/${tour.id}/plan` },
          { label: 'Lịch trình' },
        ]}
        title="Lập lịch trình theo checkpoint"
        description="Thêm các điểm dừng theo thứ tự thời gian (BR-100). Kéo để sắp xếp lại thứ tự."
        actions={<Button size="sm" icon={<Plus size={14} />}>Thêm checkpoint</Button>}
      />

      {checkpoints.length === 0 ? (
        <EmptyState
          icon={MapPin}
          title="Chưa có checkpoint nào"
          description="Thêm checkpoint đầu tiên (thường là điểm khởi hành) để bắt đầu lập lịch trình."
          action={<Button icon={<Plus size={14} />}>Thêm checkpoint</Button>}
        />
      ) : (
        <Card padded={false}>
          <div className="divide-y divide-neutral-100">
            {checkpoints.map((cp) => (
              <div key={cp.id} className="flex items-center gap-3 px-5 py-4">
                <span title="Kéo để sắp xếp" className="cursor-grab text-neutral-300">
                  <GripVertical size={16} />
                </span>
                <span className="flex size-7 shrink-0 items-center justify-center rounded-full bg-neutral-100 text-xs font-semibold text-neutral-600">
                  {cp.order}
                </span>
                <div className="flex-1">
                  <p className="text-sm font-medium text-neutral-900">{cp.destination}</p>
                  <p className="mt-0.5 text-xs text-neutral-400">
                    {TYPE_LABEL[cp.type] ?? cp.type} · Đến {cp.arrival} · Đi {cp.departure}
                  </p>
                </div>
                <Button variant="ghost" size="sm">Sửa</Button>
              </div>
            ))}
          </div>
        </Card>
      )}

      <div className="mt-5 flex gap-2">
        <Button to={`/tour-operator/tours/${tour.id}/plan`}>Lưu và quay lại kế hoạch</Button>
        <Button to={`/tour-operator/tours/${tour.id}/plan`} variant="ghost">Huỷ</Button>
      </div>
    </DashboardLayout>
  )
}
