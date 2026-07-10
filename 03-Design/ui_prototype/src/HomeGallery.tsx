import { Link } from 'react-router-dom'
import {
  ArrowRight,
  Building2,
  Compass,
  ShieldCheck,
  TrendingUp,
  Truck,
  Users,
} from 'lucide-react'
import BrandLogo from './shared/components/BrandLogo'

const ROLES = [
  {
    key: 'guest',
    label: 'Guest (Public)',
    tagline: 'Trang công khai, tìm tour, đăng nhập/đăng ký',
    count: 10,
    homePath: '/guest',
    icon: Compass,
    ready: true,
  },
  {
    key: 'school-rep',
    label: 'School Representative',
    tagline: 'Đặt tour, upload roster, xác nhận đề xuất & hợp đồng',
    count: 16,
    homePath: '/school-rep',
    icon: Building2,
    ready: true,
  },
  {
    key: 'sales',
    label: 'Sales Staff',
    tagline: 'Xử lý booking, tạo đề xuất, upload hợp đồng',
    count: 11,
    homePath: '/sales',
    icon: TrendingUp,
    ready: true,
  },
  {
    key: 'tour-manager',
    label: 'Tour Manager',
    tagline: 'Duyệt hợp đồng & kế hoạch, giám sát live, sự cố',
    count: 16,
    homePath: '/tour-manager',
    icon: ShieldCheck,
    ready: true,
  },
  {
    key: 'tour-operator',
    label: 'Tour Operator Staff',
    tagline: 'Lập kế hoạch vận hành, xe/guide/tracker, báo cáo',
    count: 20,
    homePath: '/tour-operator',
    icon: Truck,
    ready: true,
  },
  {
    key: 'admin',
    label: 'Admin',
    tagline: 'Tài khoản, phân quyền, audit log, chính sách hệ thống',
    count: 10,
    homePath: '/admin',
    icon: Users,
    ready: true,
  },
]

export default function HomeGallery() {
  return (
    <main className="min-h-screen bg-[#efefef] font-sans text-neutral-950">
      <div className="mx-auto max-w-5xl px-5 py-16">
        <BrandLogo />
        <p className="mt-8 text-xs font-semibold uppercase tracking-wide text-neutral-400">
          Hi-fi UI Prototype
        </p>
        <h1 className="mt-2 max-w-2xl text-[34px] font-medium leading-tight sm:text-[42px]">
          Toàn bộ màn hình web VentourKids (KTBMS), theo từng vai trò
        </h1>
        <p className="mt-3 max-w-xl text-sm leading-6 text-neutral-500">
          Chọn một vai trò bên dưới để duyệt qua các màn hình theo đúng screen flow đã thiết kế.
          Mỗi vai trò có sidebar liệt kê đầy đủ các màn hình để điều hướng nhanh.
        </p>

        <div className="mt-12 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {ROLES.map((role) => {
            const Icon = role.icon
            return (
              <Link
                key={role.key}
                to={role.homePath}
                className="group flex flex-col justify-between rounded-[18px] border border-neutral-200 bg-white p-6 shadow-sm transition-transform hover:-translate-y-1.5"
              >
                <div>
                  <span className="flex size-11 items-center justify-center rounded-full bg-neutral-100 text-neutral-700">
                    <Icon size={19} />
                  </span>
                  <p className="mt-4 text-[15px] font-semibold text-neutral-950">{role.label}</p>
                  <p className="mt-1.5 text-sm leading-5 text-neutral-500">{role.tagline}</p>
                </div>
                <div className="mt-6 flex items-center justify-between border-t border-neutral-100 pt-4">
                  <span className="text-xs font-medium text-neutral-400">{role.count} màn hình</span>
                  <span className="flex size-8 items-center justify-center rounded-full bg-neutral-100 text-neutral-600 transition-colors group-hover:bg-neutral-950 group-hover:text-white">
                    <ArrowRight size={14} />
                  </span>
                </div>
              </Link>
            )
          })}
        </div>
      </div>
    </main>
  )
}
