import DashboardLayout from '../../../shared/components/DashboardLayout'
import PageHeader from '../../../shared/components/PageHeader'
import Card from '../../../shared/components/Card'
import Button from '../../../shared/components/Button'
import { navGroups } from '../nav'
import { retentionCategories } from '../data'

export default function DataRetentionPolicies() {
  return (
    <DashboardLayout roleLabel="Admin System" roleSubLabel="Administrator" navGroups={navGroups}>
      <PageHeader
        eyebrow="Administrator"
        title="Data Retention Policies"
        description="Cấu hình thời gian lưu trữ và hành động áp dụng khi hết hạn cho từng nhóm dữ liệu (BR-68)."
      />
      <Card padded={false}>
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b border-neutral-200 bg-neutral-50/60">
              <th className="px-4 py-3 text-xs font-semibold uppercase tracking-wide text-neutral-400">Nhóm dữ liệu</th>
              <th className="px-4 py-3 text-xs font-semibold uppercase tracking-wide text-neutral-400">Thời gian lưu (ngày)</th>
              <th className="px-4 py-3 text-xs font-semibold uppercase tracking-wide text-neutral-400">Hành động khi hết hạn</th>
            </tr>
          </thead>
          <tbody>
            {retentionCategories.map((r) => (
              <tr key={r.id} className="border-b border-neutral-100 last:border-0">
                <td className="px-4 py-3.5">
                  <p className="font-medium text-neutral-900">{r.category}</p>
                  <p className="text-xs text-neutral-400">{r.description}</p>
                </td>
                <td className="px-4 py-3.5">
                  <input defaultValue={r.retentionDays} className="w-24 rounded-lg border border-neutral-200 px-3 py-1.5 text-sm outline-none" />
                </td>
                <td className="px-4 py-3.5">
                  <select defaultValue={r.action} className="rounded-lg border border-neutral-200 px-3 py-1.5 text-sm outline-none">
                    <option value="HARD_DELETE">HARD_DELETE</option>
                    <option value="ANONYMIZE">ANONYMIZE</option>
                    <option value="ARCHIVE">ARCHIVE</option>
                  </select>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
      <Button className="mt-5">Lưu cấu hình</Button>
    </DashboardLayout>
  )
}
