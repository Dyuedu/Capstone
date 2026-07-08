import { DollarSign, FileCheck2, Percent, Target } from 'lucide-react'
import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import StatCard from '../../../shared/components/StatCard'
import Card from '../../../shared/components/Card'
import { navGroups } from '../nav'

const MONTHLY = [
  { month: 'T1', value: 42 },
  { month: 'T2', value: 55 },
  { month: 'T3', value: 48 },
  { month: 'T4', value: 63 },
  { month: 'T5', value: 71 },
  { month: 'T6', value: 68 },
]

export default function SalesPerformance() {
  const max = Math.max(...MONTHLY.map((m) => m.value))

  return (
    <DashboardLayout roleLabel="Trần Minh Hải" roleSubLabel="Sales Staff" navGroups={navGroups}>
      <PageHeader eyebrow="Sales Staff" title="Sales Performance" description="Chỉ hiển thị dữ liệu booking do bạn phụ trách (BR-49)." />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard icon={Target} label="Booking xử lý" value="42" hint="Trong 6 tháng qua" />
        <StatCard icon={FileCheck2} label="Hợp đồng chốt" value="29" tone="success" />
        <StatCard icon={Percent} label="Tỷ lệ chốt" value="68%" tone="success" />
        <StatCard icon={DollarSign} label="Doanh thu quy đổi" value="1.84 tỷ" hint="Ước tính theo đề xuất" />
      </div>

      <Card className="mt-6">
        <p className="text-sm font-semibold text-neutral-900">Doanh số theo tháng</p>
        <div className="mt-6 flex h-48 items-end gap-4">
          {MONTHLY.map((m) => (
            <div key={m.month} className="flex flex-1 flex-col items-center gap-2">
              <div className="flex w-full flex-1 items-end">
                <div
                  className="w-full rounded-t-md bg-neutral-950 transition-all"
                  style={{ height: `${(m.value / max) * 100}%` }}
                />
              </div>
              <span className="text-xs text-neutral-400">{m.month}</span>
            </div>
          ))}
        </div>
      </Card>
    </DashboardLayout>
  )
}
