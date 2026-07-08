import type { LucideIcon } from 'lucide-react'

export default function StatCard({
  icon: Icon,
  label,
  value,
  hint,
  tone = 'neutral',
}: {
  icon: LucideIcon
  label: string
  value: string
  hint?: string
  tone?: 'neutral' | 'danger' | 'success' | 'warning'
}) {
  const toneClasses = {
    neutral: 'bg-neutral-100 text-neutral-600',
    danger: 'bg-red-50 text-red-500',
    success: 'bg-emerald-50 text-emerald-600',
    warning: 'bg-amber-50 text-amber-600',
  }[tone]

  return (
    <div className="rounded-xl border border-neutral-200 bg-white p-5">
      <div className="flex items-center justify-between">
        <p className="text-xs font-medium uppercase tracking-wide text-neutral-400">{label}</p>
        <span className={`flex size-8 items-center justify-center rounded-full ${toneClasses}`}>
          <Icon size={15} />
        </span>
      </div>
      <p className="mt-3 text-2xl font-semibold text-neutral-950">{value}</p>
      {hint && <p className="mt-1 text-xs text-neutral-400">{hint}</p>}
    </div>
  )
}
