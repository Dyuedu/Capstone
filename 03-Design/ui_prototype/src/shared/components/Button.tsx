import type { ButtonHTMLAttributes, ReactNode } from 'react'
import { Link } from 'react-router-dom'

type Variant = 'dark' | 'light' | 'outline' | 'ghost' | 'danger'
type Size = 'sm' | 'md'

const variantClasses: Record<Variant, string> = {
  dark: 'bg-neutral-950 text-white hover:bg-neutral-800',
  light: 'bg-white text-neutral-950 hover:bg-neutral-50 border border-neutral-200',
  outline: 'bg-transparent text-neutral-950 border border-neutral-300 hover:bg-neutral-50',
  ghost: 'bg-transparent text-neutral-600 hover:bg-neutral-100',
  danger: 'bg-red-500 text-white hover:bg-red-600',
}

const sizeClasses: Record<Size, string> = {
  sm: 'px-4 py-2 text-xs',
  md: 'px-5 py-2.5 text-sm',
}

type CommonProps = {
  children: ReactNode
  variant?: Variant
  size?: Size
  icon?: ReactNode
  className?: string
  to?: string
}

export default function Button({
  children,
  variant = 'dark',
  size = 'md',
  icon,
  className = '',
  to,
  ...rest
}: CommonProps & ButtonHTMLAttributes<HTMLButtonElement>) {
  const classes = `inline-flex items-center justify-center gap-2 rounded-full font-medium transition-all duration-200 hover:scale-[1.03] active:scale-[0.98] disabled:opacity-50 disabled:hover:scale-100 ${variantClasses[variant]} ${sizeClasses[size]} ${className}`

  if (to) {
    return (
      <Link to={to} className={classes}>
        {icon}
        {children}
      </Link>
    )
  }

  return (
    <button className={classes} {...rest}>
      {icon}
      {children}
    </button>
  )
}
