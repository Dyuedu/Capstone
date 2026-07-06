import { Camera, Compass, Video, X as XIcon } from 'lucide-react'
import BrandLogo from './BrandLogo'

export default function PublicFooter() {
  return (
    <footer className="mb-4 bg-white pb-16 pt-20">
      <div className="mx-auto grid max-w-5xl gap-10 px-8 md:grid-cols-[1.35fr_.55fr_.9fr_1.35fr]">
        <div>
          <BrandLogo />
          <p className="mt-4 max-w-xs text-sm leading-6 text-neutral-500">
            Nền tảng đặt tour học đường và giám sát an toàn theo thời gian thực cho nhà trường,
            phụ huynh và đội ngũ vận hành.
          </p>
        </div>
        <div>
          <p className="mb-3 text-sm font-semibold text-neutral-950">Liên kết</p>
          <ul className="space-y-2 text-sm text-neutral-500">
            <li>Trang chủ</li>
            <li>Danh sách tour</li>
            <li>Tin tức</li>
            <li>Liên hệ</li>
          </ul>
        </div>
        <div>
          <p className="mb-3 text-sm font-semibold text-neutral-950">Liên hệ</p>
          <ul className="space-y-2 text-sm text-neutral-500">
            <li>hello@ventourkids.vn</li>
            <li>+84 24 3900 8899</li>
            <li>Hà Nội, Việt Nam</li>
          </ul>
        </div>
        <div>
          <p className="mb-3 text-sm font-semibold text-neutral-950">Nhận tin tức tour mới</p>
          <div className="flex items-center rounded-full border border-neutral-200 p-1">
            <input
              placeholder="Email của bạn"
              className="w-full bg-transparent px-3 py-2 text-sm outline-none placeholder:text-neutral-400"
            />
            <button className="rounded-full bg-neutral-950 px-4 py-2 text-sm text-white">Gửi</button>
          </div>
          <div className="mt-4 flex gap-2">
            {[Video, Compass, Camera, XIcon].map((Icon, i) => (
              <span
                key={i}
                className="flex size-10 items-center justify-center rounded-full border border-neutral-200 text-neutral-500"
              >
                <Icon size={16} />
              </span>
            ))}
          </div>
        </div>
      </div>
      <p className="mx-auto mt-10 max-w-5xl px-8 text-xs text-neutral-400">
        © 2026 VentourKids. All rights reserved.
      </p>
    </footer>
  )
}
