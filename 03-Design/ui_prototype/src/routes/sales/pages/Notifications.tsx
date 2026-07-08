import { Bell, FileCheck2, MessageSquare, XCircle } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import { navGroups } from '../nav'

const ITEMS = [
  { icon: XCircle, tone: 'text-red-500 bg-red-50', title: 'Đề xuất cho THPT Chu Văn An bị từ chối', time: '10 phút trước' },
  { icon: FileCheck2, tone: 'text-emerald-500 bg-emerald-50', title: 'Hợp đồng BK-2604 đã được Tour Manager duyệt', time: '2 giờ trước' },
  { icon: MessageSquare, tone: 'text-blue-500 bg-blue-50', title: 'Tiểu học Kim Đồng vừa gửi câu hỏi qua booking', time: 'Hôm qua' },
]

export default function Notifications() {
  return (
    <DashboardLayout roleLabel="Trần Minh Hải" roleSubLabel="Sales Staff" navGroups={navGroups}>
      <PageHeader eyebrow="Sales Staff" title="Notification Center" description="Cập nhật liên quan đến booking bạn phụ trách." />
      <Card padded={false}>
        <div className="divide-y divide-neutral-100">
          {ITEMS.map((item, i) => (
            <div key={i} className="flex items-start gap-3 px-5 py-4">
              <span className={`flex size-9 shrink-0 items-center justify-center rounded-full ${item.tone}`}>
                <item.icon size={15} />
              </span>
              <div>
                <p className="text-sm text-neutral-800">{item.title}</p>
                <p className="mt-0.5 text-xs text-neutral-400">{item.time}</p>
              </div>
            </div>
          ))}
        </div>
      </Card>
      {ITEMS.length === 0 && (
        <div className="mt-10 flex justify-center text-neutral-300">
          <Bell size={32} />
        </div>
      )}
    </DashboardLayout>
  )
}
