import { Link } from 'react-router-dom'
import { MapPin, Users } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import FilterBar, { FilterSelect } from '../../../shared/components/FilterBar'
import Card from '../../../shared/components/Card'
import StatusPill from '../../../shared/components/StatusPill'
import { navGroups } from '../nav'
import { publishedTourPackages } from '../data'

export default function BrowseTourPackages() {
  return (
    <DashboardLayout roleLabel="Vũ Kim Ngân" roleSubLabel="School Representative" navGroups={navGroups}>
      <PageHeader
        eyebrow="Tour & Booking"
        title="Browse Tour Packages"
        description="Danh sách gói tour đã published, sẵn sàng để đặt cho học sinh (BR-04)."
      />
      <FilterBar placeholder="Tìm theo tên tour, điểm đến...">
        <FilterSelect label="Khối lớp" options={['Khối 1 - 5', 'Khối 3 - 5', 'Khối 4 - 8', 'Khối 6 - 9', 'Khối 6 - 12']} />
        <FilterSelect label="Số ngày" options={['1 ngày', '2 ngày', '3 ngày']} />
        <FilterSelect label="Điểm đến" options={['Hà Nội', 'Ninh Bình', 'Hòa Bình']} />
      </FilterBar>

      <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {publishedTourPackages.map((tour) => (
          <Link key={tour.id} to={`/school-rep/tours/${tour.id}`}>
            <Card padded={false} className="overflow-hidden transition-shadow hover:shadow-md">
              <div className="relative h-36 w-full overflow-hidden bg-neutral-100">
                <img src={tour.image} alt={tour.name} className="h-full w-full object-cover" />
                <span className="absolute right-3 top-3">
                  <StatusPill status={tour.status} />
                </span>
              </div>
              <div className="p-4">
                <p className="line-clamp-2 text-sm font-semibold text-neutral-900">{tour.name}</p>
                <p className="mt-1.5 flex items-center gap-1.5 text-xs text-neutral-400">
                  <MapPin size={12} /> {tour.destination} · {tour.days} ngày
                </p>
                <p className="mt-1 flex items-center gap-1.5 text-xs text-neutral-400">
                  <Users size={12} /> {tour.grade} · Sức chứa {tour.capacity}
                </p>
                <p className="mt-3 text-sm font-semibold text-neutral-950">{tour.price}</p>
              </div>
            </Card>
          </Link>
        ))}
      </div>
    </DashboardLayout>
  )
}
