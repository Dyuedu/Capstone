import { useParams } from 'react-router-dom'
import { Calendar, CheckCircle2, MapPin, ShieldCheck, Users } from 'lucide-react'
import PublicHeader from '../../shared/components/PublicHeader'
import PublicFooter from '../../shared/components/PublicFooter'
import ChatWidget from './components/ChatWidget'
import Button from '../../shared/components/Button'
import { tourPackages } from '../../shared/data/mockData'

const ITINERARY = [
  { time: '06:30', title: 'Tập trung tại trường, điểm danh lên xe' },
  { time: '08:00', title: 'Di chuyển đến điểm đến, hoạt động khởi động' },
  { time: '11:30', title: 'Ăn trưa, nghỉ ngơi' },
  { time: '13:30', title: 'Trải nghiệm hoạt động chính theo chủ đề tour' },
  { time: '16:30', title: 'Tổng kết, lên xe về trường' },
  { time: '18:00', title: 'Về đến trường, bàn giao học sinh cho phụ huynh' },
]

export default function TourDetailPage() {
  const { id } = useParams()
  const pkg = tourPackages.find((p) => p.id === id) ?? tourPackages[0]

  return (
    <main className="min-h-screen overflow-x-clip bg-[#efefef] font-sans text-neutral-950">
      <div className="bg-white">
        <PublicHeader />
        <section className="relative h-[420px] overflow-hidden">
          <img src={pkg.image} alt={pkg.name} className="size-full object-cover" />
          <div className="absolute inset-0 bg-gradient-to-t from-black/55 via-black/10 to-transparent" />
          <div className="absolute bottom-8 left-0 right-0 mx-auto max-w-5xl px-5 text-white">
            <p className="flex items-center gap-1.5 text-sm text-white/80">
              <MapPin size={14} /> {pkg.destination}
            </p>
            <h1 className="mt-2 max-w-2xl text-[32px] font-medium leading-tight sm:text-[40px]">{pkg.name}</h1>
          </div>
        </section>

        <section className="mx-auto grid max-w-5xl gap-10 px-5 py-14 lg:grid-cols-[1.6fr_1fr]">
          <div>
            <div className="flex flex-wrap gap-3">
              <span className="rounded-full bg-neutral-100 px-4 py-2 text-xs font-medium text-neutral-600">Phù hợp {pkg.grade}</span>
              <span className="rounded-full bg-neutral-100 px-4 py-2 text-xs font-medium text-neutral-600">{pkg.days} ngày</span>
              <span className="rounded-full bg-neutral-100 px-4 py-2 text-xs font-medium text-neutral-600">Sức chứa {pkg.capacity} học sinh</span>
            </div>

            <h2 className="mt-10 text-xl font-semibold">Giới thiệu tour</h2>
            <p className="mt-3 text-sm leading-7 text-neutral-500">
              Chương trình được thiết kế để học sinh vừa vui chơi vừa tích lũy kiến thức thực tế,
              đảm bảo an toàn tuyệt đối với đội ngũ hướng dẫn viên giàu kinh nghiệm, xe đưa đón đạt
              chuẩn và hệ thống giám sát vị trí, điểm danh theo thời gian thực trong suốt hành trình.
            </p>

            <h2 className="mt-10 text-xl font-semibold">Lịch trình dự kiến</h2>
            <div className="mt-4 space-y-0">
              {ITINERARY.map((item, i) => (
                <div key={i} className="flex gap-4 border-l-2 border-neutral-100 pb-6 pl-5 last:pb-0" style={{ marginLeft: '2px' }}>
                  <div className="-ml-[27px] flex size-6 shrink-0 items-center justify-center rounded-full bg-neutral-950 text-[10px] font-semibold text-white">
                    {i + 1}
                  </div>
                  <div>
                    <p className="text-xs font-semibold text-neutral-400">{item.time}</p>
                    <p className="text-sm text-neutral-800">{item.title}</p>
                  </div>
                </div>
              ))}
            </div>

            <h2 className="mt-10 text-xl font-semibold">Cam kết an toàn</h2>
            <div className="mt-4 grid gap-3 sm:grid-cols-2">
              {[
                'Điểm danh khuôn mặt + thủ công tại mỗi checkpoint',
                'Theo dõi GPS xe theo thời gian thực',
                'Hướng dẫn viên đạt chuẩn, có bảo hiểm du lịch',
                'Quy trình xử lý sự cố khẩn cấp 24/7',
              ].map((item) => (
                <div key={item} className="flex items-start gap-2 text-sm text-neutral-600">
                  <ShieldCheck size={16} className="mt-0.5 shrink-0 text-emerald-500" />
                  {item}
                </div>
              ))}
            </div>
          </div>

          <aside className="h-fit rounded-[18px] border border-neutral-200 p-6 lg:sticky lg:top-24">
            <p className="text-xs font-medium uppercase tracking-wide text-neutral-400">Giá tour</p>
            <p className="mt-1 text-2xl font-semibold text-neutral-950">{pkg.price}</p>
            <div className="mt-5 space-y-3 border-t border-neutral-100 pt-5 text-sm text-neutral-600">
              <p className="flex items-center gap-2">
                <Calendar size={15} className="text-neutral-400" /> Thời lượng: {pkg.days} ngày
              </p>
              <p className="flex items-center gap-2">
                <Users size={15} className="text-neutral-400" /> Tối đa {pkg.capacity} học sinh
              </p>
              <p className="flex items-center gap-2">
                <CheckCircle2 size={15} className="text-neutral-400" /> Đã bao gồm bảo hiểm &amp; hướng dẫn viên
              </p>
            </div>
            <Button to="/guest/login" className="mt-6 w-full justify-center">Gửi yêu cầu đặt tour</Button>
            <p className="mt-3 text-center text-xs text-neutral-400">
              Cần đăng nhập với tài khoản Đại diện Nhà trường để đặt tour.
            </p>
          </aside>
        </section>
        <PublicFooter />
      </div>
      <ChatWidget />
    </main>
  )
}
