import type { ReactNode } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { Bell, ChevronLeft, LogOut, Search, UserCircle2 } from 'lucide-react'
import BrandLogo from './BrandLogo'
import type { NavItem } from '../types'

export default function DashboardLayout({
  roleLabel,
  roleSubLabel,
  navGroups,
  children,
}: {
  roleLabel: string
  roleSubLabel: string
  navGroups: { title?: string; items: NavItem[] }[]
  children: ReactNode
}) {
  const location = useLocation()

  return (
    <div className="min-h-screen bg-[#f6f6f5] font-sans text-neutral-950">
      <div className="flex">
        {/* Sidebar */}
        <aside className="fixed inset-y-0 left-0 z-20 hidden w-64 flex-col border-r border-neutral-200 bg-white lg:flex">
          <div className="flex items-center gap-2 border-b border-neutral-200 px-5 py-5">
            <span className="scale-[0.82] origin-left">
              <BrandLogo />
            </span>
          </div>
          <div className="border-b border-neutral-100 px-5 py-4">
            <p className="text-sm font-semibold text-neutral-900">{roleLabel}</p>
            <p className="text-xs text-neutral-400">{roleSubLabel}</p>
          </div>
          <nav className="sidebar-scroll-hide flex-1 space-y-5 overflow-y-auto px-3 py-4">
            {navGroups.map((group, gi) => (
              <div key={gi}>
                {group.title && (
                  <p className="mb-1.5 px-3 text-[10px] font-semibold uppercase tracking-wider text-neutral-350 text-neutral-400">
                    {group.title}
                  </p>
                )}
                <div className="space-y-0.5">
                  {group.items.map((item) => {
                    const active = location.pathname === item.path
                    const Icon = item.icon
                    return (
                      <Link
                        key={item.id}
                        to={item.path}
                        className={`flex items-center justify-between gap-2 rounded-lg px-3 py-2 text-sm transition-colors ${
                          active
                            ? 'bg-neutral-950 text-white'
                            : 'text-neutral-600 hover:bg-neutral-100 hover:text-neutral-950'
                        }`}
                      >
                        <span className="flex items-center gap-2.5">
                          <Icon size={16} strokeWidth={2} />
                          {item.label}
                        </span>
                        {!!item.badge && (
                          <span
                            className={`flex h-5 min-w-5 items-center justify-center rounded-full px-1 text-[10px] font-semibold ${
                              active ? 'bg-white/20 text-white' : 'bg-red-500 text-white'
                            }`}
                          >
                            {item.badge}
                          </span>
                        )}
                      </Link>
                    )
                  })}
                </div>
              </div>
            ))}
          </nav>
          <div className="border-t border-neutral-100 p-3">
            <Link
              to="/"
              className="flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm text-neutral-500 hover:bg-neutral-100"
            >
              <ChevronLeft size={16} />
              Chọn actor khác
            </Link>
          </div>
        </aside>

        {/* Main column */}
        <div className="flex min-h-screen w-full flex-col lg:pl-64">
          <header className="sticky top-0 z-10 flex items-center justify-between gap-4 border-b border-neutral-200 bg-white/90 px-5 py-3 backdrop-blur sm:px-8">
            <div className="hidden items-center gap-2 rounded-full border border-neutral-200 bg-neutral-50 px-4 py-2 text-sm text-neutral-400 sm:flex sm:w-72">
              <Search size={15} />
              <span>Tìm kiếm nhanh...</span>
            </div>
            <div className="flex items-center gap-3 sm:ml-auto">
              <button
                aria-label="Thông báo"
                className="relative flex size-9 items-center justify-center rounded-full border border-neutral-200 text-neutral-500 hover:bg-neutral-50"
              >
                <Bell size={16} />
                <span className="absolute right-1.5 top-1.5 size-1.5 rounded-full bg-red-500" />
              </button>
              <div className="flex items-center gap-2 rounded-full border border-neutral-200 py-1 pl-1 pr-3">
                <span className="flex size-7 items-center justify-center rounded-full bg-neutral-950 text-white">
                  <UserCircle2 size={16} />
                </span>
                <span className="hidden text-sm font-medium text-neutral-700 sm:inline">{roleLabel}</span>
              </div>
              <button
                aria-label="Đăng xuất"
                className="hidden size-9 items-center justify-center rounded-full border border-neutral-200 text-neutral-500 hover:bg-neutral-50 sm:flex"
              >
                <LogOut size={15} />
              </button>
            </div>
          </header>
          <main className="flex-1 px-5 py-6 sm:px-8 sm:py-8">{children}</main>
        </div>
      </div>
    </div>
  )
}
