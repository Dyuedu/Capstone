type Tone = 'neutral' | 'info' | 'success' | 'warning' | 'danger'

const toneClasses: Record<Tone, string> = {
  neutral: 'bg-neutral-100 text-neutral-600',
  info: 'bg-blue-50 text-blue-600',
  success: 'bg-emerald-50 text-emerald-600',
  warning: 'bg-amber-50 text-amber-700',
  danger: 'bg-red-50 text-red-600',
}

const STATUS_TONE: Record<string, Tone> = {
  DRAFT: 'neutral',
  PENDING: 'warning',
  PENDING_REVIEW: 'warning',
  IN_CONSULTATION: 'info',
  PROPOSAL_SENT: 'info',
  ACCEPTED: 'success',
  REJECTED: 'danger',
  VOID: 'neutral',
  EXPIRED: 'neutral',
  CONTRACT_UPLOADED: 'info',
  CONTRACT_APPROVED: 'success',
  CONFIRMED: 'success',
  SUBMITTED: 'info',
  APPROVED: 'success',
  REVISION_REQUESTED: 'warning',
  LOCKED: 'success',
  READY: 'info',
  LIVE: 'danger',
  COMPLETED: 'neutral',
  CANCELLED: 'danger',
  ACTIVE: 'success',
  INACTIVE: 'neutral',
  SUSPENDED: 'danger',
  PUBLISHED: 'success',
  ARCHIVED: 'neutral',
  PRESENT: 'success',
  ABSENT: 'danger',
  LATE: 'warning',
  EXCUSED: 'info',
  UNVERIFIED: 'neutral',
  ACKNOWLEDGED: 'info',
  RESOLVED: 'success',
  ESCALATED: 'danger',
  CRITICAL: 'danger',
  HIGH: 'warning',
  MEDIUM: 'info',
  LOW: 'neutral',
  ENROLLED: 'success',
  NOT_ENROLLED: 'neutral',
  AVAILABLE: 'success',
  ASSIGNED: 'info',
  OFFLINE: 'danger',
  ONLINE: 'success',
  MAINTENANCE: 'warning',
}

export default function StatusPill({ status, label }: { status: string; label?: string }) {
  const tone = STATUS_TONE[status] ?? 'neutral'
  const text = label ?? status.replaceAll('_', ' ')
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium capitalize ${toneClasses[tone]}`}
    >
      <span className="size-1.5 rounded-full bg-current" />
      {text.toLowerCase()}
    </span>
  )
}
