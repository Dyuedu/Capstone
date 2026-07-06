import { Mail, MapPin, Phone } from 'lucide-react'
import PublicHeader from '../../shared/components/PublicHeader'
import PublicFooter from '../../shared/components/PublicFooter'
import ChatWidget from './components/ChatWidget'
import Button from '../../shared/components/Button'

export default function ContactPage() {
  return (
    <main className="min-h-screen overflow-x-clip bg-[#efefef] font-sans text-neutral-950">
      <div className="bg-white">
        <PublicHeader />
        <section className="mx-auto grid max-w-5xl gap-12 px-5 py-16 lg:grid-cols-[1fr_1.2fr]">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-neutral-400">Liên hệ</p>
            <h1 className="mt-2 text-[36px] font-medium leading-tight sm:text-[44px]">
              Cùng lên kế hoạch cho chuyến đi tiếp theo
            </h1>
            <p className="mt-4 max-w-md text-sm leading-6 text-neutral-500">
              Đội ngũ tư vấn của VentourKids sẵn sàng hỗ trợ nhà trường xây dựng chương trình phù hợp nhất.
            </p>
            <div className="mt-8 space-y-4 text-sm text-neutral-600">
              <p className="flex items-center gap-3">
                <span className="flex size-9 items-center justify-center rounded-full bg-neutral-100"><Phone size={15} /></span>
                +84 24 3900 8899
              </p>
              <p className="flex items-center gap-3">
                <span className="flex size-9 items-center justify-center rounded-full bg-neutral-100"><Mail size={15} /></span>
                hello@ventourkids.vn
              </p>
              <p className="flex items-center gap-3">
                <span className="flex size-9 items-center justify-center rounded-full bg-neutral-100"><MapPin size={15} /></span>
                Tầng 5, Toà Sunshine, Cầu Giấy, Hà Nội
              </p>
            </div>
          </div>

          <form className="rounded-[18px] border border-neutral-200 p-6 sm:p-8">
            <div className="grid gap-4 sm:grid-cols-2">
              <label className="block">
                <span className="mb-1.5 block text-xs font-medium text-neutral-500">Họ và tên</span>
                <input className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none focus:border-neutral-400" placeholder="Nguyễn Văn A" />
              </label>
              <label className="block">
                <span className="mb-1.5 block text-xs font-medium text-neutral-500">Trường học</span>
                <input className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none focus:border-neutral-400" placeholder="THCS Nguyễn Trãi" />
              </label>
              <label className="block sm:col-span-2">
                <span className="mb-1.5 block text-xs font-medium text-neutral-500">Email</span>
                <input className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none focus:border-neutral-400" placeholder="ban@school.edu.vn" />
              </label>
              <label className="block sm:col-span-2">
                <span className="mb-1.5 block text-xs font-medium text-neutral-500">Nội dung cần tư vấn</span>
                <textarea
                  rows={4}
                  className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none focus:border-neutral-400"
                  placeholder="Chúng tôi cần tư vấn tour cho khối 6, dự kiến 90 học sinh..."
                />
              </label>
            </div>
            <Button className="mt-5 w-full justify-center">Gửi yêu cầu tư vấn</Button>
          </form>
        </section>
        <PublicFooter />
      </div>
      <ChatWidget />
    </main>
  )
}
