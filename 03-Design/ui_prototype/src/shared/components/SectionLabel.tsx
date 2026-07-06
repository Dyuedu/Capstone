import { Sparkles } from 'lucide-react'

export default function SectionLabel({ children }: { children: string }) {
  return (
    <div className="mb-8 flex items-center justify-center gap-2">
      <span className="rounded-full border border-neutral-200 bg-white px-5 py-3 text-sm font-medium text-neutral-700">
        {children}
      </span>
      <span className="flex size-11 items-center justify-center rounded-full border border-neutral-200 bg-white">
        <Sparkles size={17} className="text-neutral-500" />
      </span>
    </div>
  )
}
