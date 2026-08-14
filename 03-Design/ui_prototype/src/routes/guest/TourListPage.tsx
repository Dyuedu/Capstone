import { Link } from 'react-router-dom'
import { ArrowRight, MapPin, Users } from 'lucide-react'
import PublicHeader from '../../shared/components/PublicHeader'
import PublicFooter from '../../shared/components/PublicFooter'
import ChatWidget from './components/ChatWidget'
import { FilterSelect } from '../../shared/components/FilterBar'
import { tourPackages } from '../../shared/data/mockData'

export default function TourListPage() {
  return (
    <main className="min-h-screen overflow-x-clip bg-[#efefef] font-sans text-neutral-950">
      <div className="bg-white">
        <PublicHeader />
        <section className="mx-auto max-w-5xl px-5 pb-20 pt-14">
          <p className="text-xs font-semibold uppercase tracking-wide text-neutral-400">Danh sách tour</p>
          <h1 className="mt-2 text-[36px] font-medium leading-tight sm:text-[44px]">
            Tất cả tour đang mở đặt chỗ
          </h1>
          <p className="mt-3 max-w-lg text-sm leading-6 text-neutral-500">
            {tourPackages.length} tour đã được kiểm định an toàn, sẵn sàng cho năm học 2026.
          </p>

          <div className="mt-8 flex flex-wrap items-center gap-3">
            <FilterSelect label="Khối lớp" options={['Khối 1-5', 'Khối 6-9', 'Khối 6-12']} />
            <FilterSelect label="Số ngày" options={['1 ngày', '2 ngày', '3 ngày']} />
            <FilterSelect label="Sắp xếp: Giá tăng dần" options={['Giá giảm dần', 'Mới nhất']} />
          </div>

          <div className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {tourPackages.map((pkg) => (
              <Link
                key={pkg.id}
                to={`/guest/tours/${pkg.id}`}
                className="group overflow-hidden rounded-[16px] bg-white shadow-sm ring-1 ring-neutral-100 transition-transform hover:-translate-y-2"
              >
                <div className="overflow-hidden">
                  <img src={pkg.image} alt={pkg.name} className="h-[190px] w-full object-cover transition-transform duration-500 group-hover:scale-105" />
                </div>
                <div className="p-5">
                  <p className="flex items-center gap-1.5 text-xs font-medium text-neutral-400">
                    <MapPin size={12} /> {pkg.destination} · {pkg.days} ngày
                  </p>
                  <p className="mt-1.5 text-[15px] font-semibold leading-6 text-neutral-950">{pkg.name}</p>
                  <p className="mt-1.5 flex items-center gap-1.5 text-xs text-neutral-400">
                    <Users size={12} /> Phù hợp {pkg.grade} · Sức chứa {pkg.capacity} HS
                  </p>
                  <div className="mt-4 flex items-center justify-between border-t border-neutral-100 pt-4">
                    <span className="text-sm font-semibold text-neutral-950">{pkg.price}</span>
                    <span className="flex size-8 items-center justify-center rounded-full bg-neutral-100 text-neutral-600 transition-colors group-hover:bg-neutral-950 group-hover:text-white">
                      <ArrowRight size={14} />
                    </span>
                  </div>
                </div>
              </Link>
            ))}
          </div>
        </section>
        <PublicFooter />
      </div>
      <ChatWidget />
    </main>
  )
}
