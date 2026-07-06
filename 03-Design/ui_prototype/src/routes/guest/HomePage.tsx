import { Link } from 'react-router-dom'
import { ArrowRight, ShieldCheck, Star } from 'lucide-react'
import PublicHeader from '../../shared/components/PublicHeader'
import PublicFooter from '../../shared/components/PublicFooter'
import SectionLabel from '../../shared/components/SectionLabel'
import Button from '../../shared/components/Button'
import ChatWidget from './components/ChatWidget'
import { tourPackages, news } from '../../shared/data/mockData'

const HERO_IMAGE =
  'https://images.unsplash.com/photo-1441974231531-c6227db76b6e?auto=format&fit=crop&w=2400&q=85'
const RAIL_IMAGES = [
  'https://images.unsplash.com/photo-1528117411550-a4fd5f523fdf?auto=format&fit=crop&w=700&q=80',
  'https://images.unsplash.com/photo-1555921015-5532091f6026?auto=format&fit=crop&w=700&q=80',
  'https://images.unsplash.com/photo-1504280390367-361c6d9f38f4?auto=format&fit=crop&w=700&q=80',
]

const MOMENTS = [
  { title: 'Điểm danh khuôn mặt tại mỗi checkpoint', image: 'https://images.unsplash.com/photo-1503676260728-1c00da094a0b?auto=format&fit=crop&w=700&q=80' },
  { title: 'Theo dõi vị trí xe theo thời gian thực', image: 'https://images.unsplash.com/photo-1494783367193-149034c05e8f?auto=format&fit=crop&w=700&q=80' },
  { title: 'Hướng dẫn viên giàu kinh nghiệm', image: 'https://images.unsplash.com/photo-1543269865-cbf427effbad?auto=format&fit=crop&w=700&q=80' },
  { title: 'Phụ huynh xem ảnh, video được duyệt', image: 'https://images.unsplash.com/photo-1472162072942-cd5147eb3902?auto=format&fit=crop&w=700&q=80' },
]

const STEPS = [
  { n: '01', title: 'Chọn gói tour', desc: 'Duyệt danh sách tour đã được kiểm định theo khối lớp.' },
  { n: '02', title: 'Gửi yêu cầu đặt tour', desc: 'Nhà trường gửi thông tin số học sinh và ngày mong muốn.' },
  { n: '03', title: 'Xác nhận & ký hợp đồng', desc: 'Nhận báo giá, xác nhận và tải hồ sơ học sinh.' },
  { n: '04', title: 'Theo dõi trong ngày tour', desc: 'Giám sát điểm danh, vị trí và sự cố theo thời gian thực.' },
]

export default function HomePage() {
  return (
    <main className="min-h-screen overflow-x-clip bg-[#efefef] font-sans text-neutral-950">
      <div className="bg-white">
        {/* Hero */}
        <section className="relative flex min-h-[720px] flex-col overflow-hidden rounded-b-[22px]">
          <img src={HERO_IMAGE} alt="Vườn quốc gia Cúc Phương" className="absolute inset-0 size-full object-cover object-center" />
          <div className="absolute inset-0 bg-gradient-to-b from-black/45 via-black/20 to-black/55" />
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_82%_10%,rgba(255,137,75,0.28),transparent_45%)]" />
          <div className="relative z-10">
            <PublicHeader transparent />
          </div>
          <div className="relative z-10 mx-auto mt-10 flex max-w-[820px] flex-col items-center px-5 text-center text-white">
            <span className="rounded-full border border-white/35 bg-white/18 px-5 py-2.5 text-xs font-medium backdrop-blur-md">
              Nền tảng đặt tour &amp; giám sát an toàn học đường
            </span>
            <h1 className="mt-6 text-[clamp(36px,6.2vw,58px)] font-light leading-[1.08]">
              Mỗi chuyến đi học đường,
              <br />
              <span className="font-semibold">an toàn được đặt lên hàng đầu</span>
            </h1>
          </div>
          <div className="relative z-10 mb-14 mt-auto flex flex-col items-center gap-6 px-5 pb-4 lg:flex-row lg:items-end lg:justify-between lg:px-[12%]">
            <div className="w-full max-w-[280px] rounded-[18px] border border-white/25 bg-white/14 p-5 text-white shadow-[0_18px_50px_rgba(0,0,0,0.22)] backdrop-blur-md">
              <div className="flex items-center gap-1 text-amber-400">
                {[0, 1, 2, 3, 4].map((i) => (
                  <Star key={i} size={13} fill="currentColor" strokeWidth={0} />
                ))}
                <span className="ml-1 text-xs text-white/80">4.9/5 · 320+ đánh giá</span>
              </div>
              <p className="mt-3 text-sm leading-6 text-white/85">
                Hơn 500 trường học đã đồng hành cùng VentourKids trong các chuyến trải nghiệm ngoại khóa.
              </p>
              <Button to="/guest/tours" variant="light" size="sm" className="mt-4" icon={<ArrowRight size={14} />}>
                Đặt tour ngay
              </Button>
            </div>
            <div className="hidden gap-4 lg:flex">
              {RAIL_IMAGES.map((src, i) => (
                <img
                  key={i}
                  src={src}
                  alt=""
                  className={`h-[238px] rounded-[22px] object-cover shadow-[0_18px_40px_rgba(0,0,0,0.25)] ${i === 0 ? 'w-[220px]' : 'w-[136px]'}`}
                />
              ))}
            </div>
          </div>
        </section>

        {/* Moments */}
        <section className="overflow-hidden py-24">
          <div className="mx-auto max-w-[620px] px-5 text-center">
            <SectionLabel>An toàn theo từng khoảnh khắc</SectionLabel>
            <h2 className="text-[36px] font-medium leading-tight sm:text-[44px]">
              Giám sát <span className="text-neutral-400">xuyên suốt hành trình</span>
            </h2>
            <p className="mt-5 text-base leading-7 text-neutral-500">
              Từ lúc lên xe đến khi về trường, mọi hoạt động đều được ghi nhận minh bạch cho nhà trường và phụ huynh.
            </p>
          </div>
          <div className="mt-16 flex gap-4 overflow-x-auto px-5 pb-2 sm:justify-center">
            {MOMENTS.map((m) => (
              <div key={m.title} className="w-[250px] shrink-0 overflow-hidden rounded-[18px] bg-white shadow-sm transition-transform hover:-translate-y-2">
                <img src={m.image} alt="" className="h-[220px] w-full object-cover" />
                <p className="p-4 text-sm font-medium leading-5 text-neutral-800">{m.title}</p>
              </div>
            ))}
          </div>
        </section>

        {/* Packages */}
        <section className="mx-auto max-w-[1080px] px-5 py-20">
          <div className="mx-auto max-w-[760px] text-center">
            <SectionLabel>Gói tour đề xuất</SectionLabel>
            <h2 className="text-[36px] font-medium leading-tight sm:text-[44px]">
              Tour học đường <span className="text-neutral-400">đã được kiểm định</span>
            </h2>
          </div>
          <div className="mt-14 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {tourPackages.slice(0, 3).map((pkg) => (
              <Link
                key={pkg.id}
                to={`/guest/tours/${pkg.id}`}
                className="group overflow-hidden rounded-[16px] bg-white shadow-sm transition-transform hover:-translate-y-2"
              >
                <div className="overflow-hidden">
                  <img src={pkg.image} alt={pkg.name} className="h-[200px] w-full object-cover transition-transform duration-500 group-hover:scale-105" />
                </div>
                <div className="p-5">
                  <p className="text-xs font-medium text-neutral-400">{pkg.destination} · {pkg.days} ngày</p>
                  <p className="mt-1.5 text-[15px] font-semibold leading-6 text-neutral-950">{pkg.name}</p>
                  <div className="mt-4 flex items-center justify-between">
                    <span className="text-sm font-semibold text-neutral-950">{pkg.price}</span>
                    <span className="flex size-8 items-center justify-center rounded-full bg-neutral-100 text-neutral-600 transition-colors group-hover:bg-neutral-950 group-hover:text-white">
                      <ArrowRight size={14} />
                    </span>
                  </div>
                </div>
              </Link>
            ))}
          </div>
          <div className="mt-10 text-center">
            <Button to="/guest/tours" variant="outline">Xem tất cả tour</Button>
          </div>
        </section>

        {/* Trust */}
        <section className="bg-neutral-950 py-20 text-white">
          <div className="mx-auto grid max-w-[980px] gap-8 px-5 sm:grid-cols-3">
            <div className="flex items-start gap-3">
              <ShieldCheck size={22} className="mt-1 shrink-0 text-emerald-400" />
              <div>
                <p className="text-2xl font-semibold">500+</p>
                <p className="mt-1 text-sm text-white/60">Trường học tin dùng trên toàn quốc</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <ShieldCheck size={22} className="mt-1 shrink-0 text-emerald-400" />
              <div>
                <p className="text-2xl font-semibold">120.000+</p>
                <p className="mt-1 text-sm text-white/60">Học sinh được theo dõi an toàn mỗi năm</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <ShieldCheck size={22} className="mt-1 shrink-0 text-emerald-400" />
              <div>
                <p className="text-2xl font-semibold">99.6%</p>
                <p className="mt-1 text-sm text-white/60">Tỷ lệ điểm danh chính xác theo checkpoint</p>
              </div>
            </div>
          </div>
        </section>

        {/* Process */}
        <section className="mx-auto max-w-[940px] px-5 py-20">
          <h2 className="text-[40px] font-medium leading-none tracking-tight sm:text-[64px]">
            Đặt tour trong 4 bước
          </h2>
          <div className="mt-14 grid gap-3 md:grid-cols-2">
            {STEPS.map((step, i) => (
              <div
                key={step.n}
                className={`flex items-start gap-4 rounded-[16px] p-5 transition-transform hover:-translate-y-1 ${i === 0 ? 'bg-neutral-100' : 'bg-white'}`}
              >
                <span className="flex size-11 shrink-0 items-center justify-center rounded-xl bg-white text-sm font-semibold text-neutral-950 shadow-sm">
                  {step.n}
                </span>
                <div>
                  <p className="text-[15px] font-semibold text-neutral-950">{step.title}</p>
                  <p className="mt-1 text-sm leading-6 text-neutral-500">{step.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* News teaser */}
        <section className="mx-auto max-w-[1080px] px-5 py-20">
          <div className="mb-10 flex items-end justify-between">
            <h2 className="text-[32px] font-medium leading-tight">Tin tức &amp; thông báo</h2>
            <Link to="/guest/news" className="text-sm font-medium text-neutral-500 hover:text-neutral-950">
              Xem tất cả
            </Link>
          </div>
          <div className="grid gap-6 sm:grid-cols-3">
            {news.map((n) => (
              <div key={n.id} className="overflow-hidden rounded-[16px] bg-white shadow-sm">
                <img src={n.image} alt="" className="h-[150px] w-full object-cover" />
                <div className="p-4">
                  <p className="text-xs text-neutral-400">{n.date}</p>
                  <p className="mt-1.5 text-sm font-semibold leading-5 text-neutral-950">{n.title}</p>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Footer CTA */}
        <section className="relative flex min-h-[420px] w-screen -translate-x-1/2 items-center justify-center left-1/2 overflow-hidden text-center">
          <img
            src="https://images.unsplash.com/photo-1500534314209-a25ddb2bd429?auto=format&fit=crop&w=2000&q=80"
            alt=""
            className="absolute inset-0 size-full object-cover"
          />
          <div className="absolute inset-0 bg-black/45" />
          <div className="relative z-10 px-5 text-white">
            <h2 className="text-[32px] font-medium leading-tight sm:text-[44px]">Sẵn sàng cho chuyến đi tiếp theo?</h2>
            <p className="mx-auto mt-3 max-w-md text-sm text-white/75">
              Gửi yêu cầu đặt tour ngay hôm nay, đội ngũ tư vấn sẽ phản hồi trong 24 giờ.
            </p>
            <Button to="/guest/login" variant="light" className="mt-6">Đặt tour ngay</Button>
          </div>
        </section>

        <PublicFooter />
      </div>
      <ChatWidget />
    </main>
  )
}
