import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { Star } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { bookings } from '../data'

function StarRating({ label, value, onChange }: { label: string; value: number; onChange: (v: number) => void }) {
  return (
    <div className="flex items-center justify-between py-2.5">
      <span className="text-sm text-neutral-700">{label}</span>
      <div className="flex items-center gap-1">
        {[1, 2, 3, 4, 5].map((n) => (
          <button key={n} type="button" onClick={() => onChange(n)} aria-label={`${label}: ${n} sao`}>
            <Star size={20} className={n <= value ? 'fill-amber-400 text-amber-400' : 'text-neutral-200'} />
          </button>
        ))}
      </div>
    </div>
  )
}

export default function SubmitTourFeedback() {
  const { id } = useParams()
  const booking = bookings.find((b) => b.id === id) ?? bookings[0]

  const [ratings, setRatings] = useState({ overall: 5, vehicle: 4, safety: 5, guide: 5, destination: 4 })

  const setRating = (key: keyof typeof ratings) => (v: number) => setRatings((prev) => ({ ...prev, [key]: v }))

  return (
    <DashboardLayout roleLabel="Vũ Kim Ngân" roleSubLabel="School Representative" navGroups={navGroups}>
      <PageHeader
        crumbs={[
          { label: 'Booking List', to: '/school-rep/bookings' },
          { label: booking.id, to: `/school-rep/bookings/${booking.id}` },
          { label: 'Phản hồi' },
        ]}
        title="Gửi Phản hồi Sau Tour"
        description={`${booking.tour} · Đã hoàn thành ngày ${booking.date} (BR-107)`}
      />
      <Card className="max-w-xl">
        <div className="divide-y divide-neutral-100">
          <StarRating label="Đánh giá tổng thể" value={ratings.overall} onChange={setRating('overall')} />
          <StarRating label="Chất lượng xe đưa đón" value={ratings.vehicle} onChange={setRating('vehicle')} />
          <StarRating label="Mức độ an toàn" value={ratings.safety} onChange={setRating('safety')} />
          <StarRating label="Hướng dẫn viên" value={ratings.guide} onChange={setRating('guide')} />
          <StarRating label="Điểm đến / chương trình" value={ratings.destination} onChange={setRating('destination')} />
        </div>
        <label className="mt-4 block">
          <span className="mb-1.5 block text-xs font-medium text-neutral-500">Nhận xét thêm</span>
          <textarea
            rows={4}
            className="w-full rounded-xl border border-neutral-200 px-4 py-2.5 text-sm outline-none"
            placeholder="Chia sẻ trải nghiệm của học sinh, giáo viên đi kèm và góp ý để cải thiện các tour tiếp theo..."
          />
        </label>
        <div className="mt-5 flex gap-2">
          <Button to={`/school-rep/bookings/${booking.id}`}>Gửi phản hồi</Button>
          <Button to={`/school-rep/bookings/${booking.id}`} variant="ghost">Huỷ</Button>
        </div>
      </Card>
    </DashboardLayout>
  )
}
