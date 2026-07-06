import type { HTMLAttributes, ReactNode } from 'react'

export default function Card({
  children,
  className = '',
  padded = true,
  ...rest
}: { children: ReactNode; padded?: boolean } & HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={`rounded-xl border border-neutral-200 bg-white ${padded ? 'p-5' : ''} ${className}`}
      {...rest}
    >
      {children}
    </div>
  )
}
