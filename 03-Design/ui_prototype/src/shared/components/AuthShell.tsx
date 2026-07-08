import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import BrandLogo from './BrandLogo'

const HERO_IMAGE =
  'https://images.unsplash.com/photo-1493934558415-9d19f0b2b4d2?auto=format&fit=crop&w=1800&q=80'

export default function AuthShell({
  title,
  subtitle,
  children,
  footer,
}: {
  title: string
  subtitle: string
  children: ReactNode
  footer?: ReactNode
}) {
  return (
    <main className="relative flex min-h-screen items-center justify-center overflow-hidden bg-neutral-950 font-sans">
      <img src={HERO_IMAGE} alt="" className="absolute inset-0 size-full object-cover object-center" />
      <div className="absolute inset-0 bg-gradient-to-b from-black/50 via-black/35 to-black/60" />
      <Link to="/guest" className="absolute left-8 top-7 z-10">
        <BrandLogo light />
      </Link>
      <div className="relative z-10 w-full max-w-[420px] rounded-[24px] border border-white/25 bg-white/14 p-8 text-white shadow-[0_22px_62px_rgba(0,0,0,0.35)] backdrop-blur-md">
        <h1 className="text-2xl font-semibold">{title}</h1>
        <p className="mt-1.5 text-sm text-white/70">{subtitle}</p>
        <div className="mt-6 space-y-4">{children}</div>
        {footer && <div className="mt-6 text-center text-sm text-white/70">{footer}</div>}
      </div>
    </main>
  )
}

export function AuthInput({
  label,
  type = 'text',
  placeholder,
}: {
  label: string
  type?: string
  placeholder?: string
}) {
  return (
    <label className="block">
      <span className="mb-1.5 block text-xs font-medium text-white/80">{label}</span>
      <input
        type={type}
        placeholder={placeholder}
        className="w-full rounded-xl border border-white/25 bg-white/10 px-4 py-3 text-sm text-white placeholder:text-white/40 outline-none focus:border-white/50"
      />
    </label>
  )
}
