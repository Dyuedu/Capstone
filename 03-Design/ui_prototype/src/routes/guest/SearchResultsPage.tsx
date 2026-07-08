import { Link } from 'react-router-dom'
import { ArrowRight, Search } from 'lucide-react'
import PublicHeader from '../../shared/components/PublicHeader'
import PublicFooter from '../../shared/components/PublicFooter'
import ChatWidget from './components/ChatWidget'
import { tourPackages } from '../../shared/data/mockData'

export default function SearchResultsPage() {
  const results = tourPackages.slice(0, 4)

  return (
    <main className="min-h-screen overflow-x-clip bg-[#efefef] font-sans text-neutral-950">
      <div className="bg-white">
        <PublicHeader />
        <section className="mx-auto max-w-5xl px-5 pb-20 pt-14">
          <div className="mx-auto flex max-w-xl items-center gap-2 rounded-full border border-neutral-200 bg-white px-5 py-3.5 shadow-sm">
            <Search size={16} className="text-neutral-400" />
            <input
              defaultValue="Cúc Phương"
              className="w-full bg-transparent text-sm outline-none placeholder:text-neutral-400"
              placeholder="Tìm theo tên tour, điểm đến..."
            />
          </div>
          <p className="mt-6 text-sm text-neutral-500">
            Tìm thấy <span className="font-semibold text-neutral-950">{results.length} kết quả</span> cho "Cúc Phương"
          </p>

          <div className="mt-6 space-y-4">
            {results.map((pkg) => (
              <Link
                key={pkg.id}
                to={`/guest/tours/${pkg.id}`}
                className="group flex flex-col gap-4 rounded-[16px] border border-neutral-100 bg-white p-4 shadow-sm transition-transform hover:-translate-y-1 sm:flex-row sm:items-center"
              >
                <img src={pkg.image} alt="" className="h-[130px] w-full rounded-[12px] object-cover sm:w-[200px]" />
                <div className="flex-1">
                  <p className="text-xs font-medium text-neutral-400">{pkg.destination} · {pkg.days} ngày · {pkg.grade}</p>
                  <p className="mt-1 text-[15px] font-semibold text-neutral-950">{pkg.name}</p>
                  <p className="mt-2 text-sm font-semibold text-neutral-700">{pkg.price}</p>
                </div>
                <span className="flex size-9 shrink-0 items-center justify-center rounded-full bg-neutral-100 text-neutral-600 transition-colors group-hover:bg-neutral-950 group-hover:text-white">
                  <ArrowRight size={15} />
                </span>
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
