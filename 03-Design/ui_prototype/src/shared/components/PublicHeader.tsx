import { Link, useLocation } from 'react-router-dom'
import BrandLogo from './BrandLogo'
import Button from './Button'

const NAV = [
  { label: 'Trang chủ', to: '/guest' },
  { label: 'Tour', to: '/guest/tours' },
  { label: 'Tin tức', to: '/guest/news' },
  { label: 'Liên hệ', to: '/guest/contact' },
]

export default function PublicHeader({ transparent = false }: { transparent?: boolean }) {
  const location = useLocation()

  return (
    <header
      className={`sticky top-0 z-30 ${
        transparent ? 'bg-transparent' : 'border-b border-neutral-200 bg-white/90 backdrop-blur'
      }`}
    >
      <div className="mx-auto flex max-w-6xl items-center justify-between px-5 py-4">
        <Link to="/guest">
          <BrandLogo light={transparent} />
        </Link>
        <nav
          className={`hidden items-center gap-1 rounded-full p-1 text-sm md:flex ${
            transparent
              ? 'border border-white/35 bg-white/18 backdrop-blur-md'
              : 'border border-neutral-200 bg-white'
          }`}
        >
          {NAV.map((item) => (
            <Link
              key={item.to}
              to={item.to}
              className={`rounded-full px-4 py-2 transition-colors ${
                location.pathname === item.to
                  ? transparent
                    ? 'bg-white/25 text-white'
                    : 'bg-neutral-100 text-neutral-950'
                  : transparent
                    ? 'text-white/85 hover:bg-white/10'
                    : 'text-neutral-600 hover:bg-neutral-50'
              }`}
            >
              {item.label}
            </Link>
          ))}
        </nav>
        <div className="flex items-center gap-2">
          <Link
            to="/guest/login"
            className={`hidden text-sm font-medium sm:inline ${transparent ? 'text-white/85 hover:text-white' : 'text-neutral-600 hover:text-neutral-950'}`}
          >
            Đăng nhập
          </Link>
          <Button to="/guest/tours" variant={transparent ? 'light' : 'dark'} size="sm">
            Đặt tour
          </Button>
        </div>
      </div>
    </header>
  )
}
