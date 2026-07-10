import { Compass } from 'lucide-react'

export default function BrandLogo({ light = false }: { light?: boolean }) {
  return (
    <div className={`flex items-center gap-2.5 ${light ? 'text-white' : 'text-neutral-950'}`}>
      <span
        className={`flex size-9 items-center justify-center rounded-full border-2 ${
          light ? 'border-white' : 'border-neutral-950'
        }`}
      >
        <Compass size={18} strokeWidth={2} />
      </span>
      <span className="text-[22px] font-semibold leading-none">VentourKids</span>
    </div>
  )
}
