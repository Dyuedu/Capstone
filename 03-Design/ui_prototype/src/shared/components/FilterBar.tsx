import type { ReactNode } from 'react'
import { Search } from 'lucide-react'

export default function FilterBar({
  placeholder = 'Tìm kiếm...',
  children,
}: {
  placeholder?: string
  children?: ReactNode
}) {
  return (
    <div className="mb-4 flex flex-wrap items-center gap-3">
      <div className="flex min-w-[220px] flex-1 items-center gap-2 rounded-full border border-neutral-200 bg-white px-4 py-2.5 text-sm text-neutral-400">
        <Search size={15} />
        <input placeholder={placeholder} className="w-full bg-transparent outline-none placeholder:text-neutral-400" />
      </div>
      {children}
    </div>
  )
}

export function FilterSelect({ label, options }: { label: string; options: string[] }) {
  return (
    <select className="rounded-full border border-neutral-200 bg-white px-4 py-2.5 text-sm text-neutral-600 outline-none">
      <option>{label}</option>
      {options.map((opt) => (
        <option key={opt}>{opt}</option>
      ))}
    </select>
  )
}
