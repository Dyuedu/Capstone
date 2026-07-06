import { accounts, auditLogs, schools } from '../../shared/data/mockData'

// Re-export shared mock data so Admin pages have a single import surface.
export { accounts, auditLogs, schools }

export const roles = [
  {
    id: 'ADMIN',
    name: 'Administrator',
    description: 'Toàn quyền quản trị hệ thống, phân quyền, cấu hình chính sách.',
    accountCount: 1,
    permissionCount: 42,
  },
  {
    id: 'SALES_STAFF',
    name: 'Sales Staff',
    description: 'Tiếp nhận booking, tư vấn, tạo đề xuất và hợp đồng.',
    accountCount: 3,
    permissionCount: 18,
  },
  {
    id: 'SCHOOL_REP',
    name: 'School Representative',
    description: 'Đại diện nhà trường, gửi yêu cầu đặt tour, quản lý roster học sinh.',
    accountCount: 6,
    permissionCount: 14,
  },
  {
    id: 'TOUR_MANAGER',
    name: 'Tour Manager',
    description: 'Duyệt hợp đồng, phân bổ nguồn lực, giám sát vận hành tour.',
    accountCount: 2,
    permissionCount: 26,
  },
  {
    id: 'TOUR_OPERATOR',
    name: 'Tour Operator',
    description: 'Lập kế hoạch vận hành, phân công hướng dẫn viên, phương tiện.',
    accountCount: 4,
    permissionCount: 22,
  },
  {
    id: 'TOUR_GUIDE',
    name: 'Tour Guide',
    description: 'Điểm danh, giám sát an toàn học sinh trong suốt chuyến đi.',
    accountCount: 9,
    permissionCount: 12,
  },
  {
    id: 'TEACHER',
    name: 'Teacher',
    description: 'Đồng hành cùng học sinh, điểm danh, báo cáo sự cố.',
    accountCount: 15,
    permissionCount: 10,
  },
  {
    id: 'PARENT',
    name: 'Parent',
    description: 'Theo dõi hành trình con em, nhận thông báo, xem media.',
    accountCount: 128,
    permissionCount: 6,
  },
  {
    id: 'OBSERVER',
    name: 'Observer',
    description: 'Quyền xem giới hạn, phục vụ giám sát/kiểm toán nội bộ.',
    accountCount: 2,
    permissionCount: 4,
  },
]

export type PermissionRow = {
  id: string
  featureCode: string
  action: string
  scope: string
}

export const rolePermissions: Record<string, PermissionRow[]> = {
  ADMIN: [
    { id: 'P-001', featureCode: 'ACCOUNT', action: 'MANAGE', scope: 'ALL' },
    { id: 'P-002', featureCode: 'ROLE_PERMISSION', action: 'MANAGE', scope: 'ALL' },
    { id: 'P-003', featureCode: 'AUDIT_LOG', action: 'READ', scope: 'ALL' },
    { id: 'P-004', featureCode: 'SYSTEM_POLICY', action: 'MANAGE', scope: 'ALL' },
  ],
  SALES_STAFF: [
    { id: 'P-101', featureCode: 'BOOKING_REQUEST', action: 'READ', scope: 'ASSIGNED' },
    { id: 'P-102', featureCode: 'BOOKING_REQUEST', action: 'UPDATE', scope: 'ASSIGNED' },
    { id: 'P-103', featureCode: 'PROPOSAL', action: 'CREATE', scope: 'ASSIGNED' },
    { id: 'P-104', featureCode: 'CONTRACT', action: 'CREATE', scope: 'ASSIGNED' },
  ],
  SCHOOL_REP: [
    { id: 'P-201', featureCode: 'BOOKING_REQUEST', action: 'CREATE', scope: 'OWN_SCHOOL' },
    { id: 'P-202', featureCode: 'STUDENT_ROSTER', action: 'MANAGE', scope: 'OWN_SCHOOL' },
  ],
  TOUR_MANAGER: [
    { id: 'P-301', featureCode: 'CONTRACT', action: 'APPROVE', scope: 'ALL' },
    { id: 'P-302', featureCode: 'OPERATION_PLAN', action: 'READ', scope: 'ALL' },
    { id: 'P-303', featureCode: 'INCIDENT', action: 'ESCALATE', scope: 'ALL' },
  ],
  TOUR_OPERATOR: [
    { id: 'P-401', featureCode: 'OPERATION_PLAN', action: 'MANAGE', scope: 'ASSIGNED' },
    { id: 'P-402', featureCode: 'VEHICLE', action: 'ASSIGN', scope: 'ASSIGNED' },
    { id: 'P-403', featureCode: 'GUIDE_ASSIGNMENT', action: 'MANAGE', scope: 'ASSIGNED' },
  ],
  TOUR_GUIDE: [
    { id: 'P-501', featureCode: 'ATTENDANCE', action: 'CREATE', scope: 'ASSIGNED_TOUR' },
    { id: 'P-502', featureCode: 'INCIDENT', action: 'CREATE', scope: 'ASSIGNED_TOUR' },
  ],
  TEACHER: [
    { id: 'P-601', featureCode: 'ATTENDANCE', action: 'READ', scope: 'ASSIGNED_TOUR' },
    { id: 'P-602', featureCode: 'INCIDENT', action: 'CREATE', scope: 'ASSIGNED_TOUR' },
  ],
  PARENT: [
    { id: 'P-701', featureCode: 'LOCATION', action: 'READ', scope: 'OWN_CHILD' },
    { id: 'P-702', featureCode: 'MEDIA', action: 'READ', scope: 'OWN_CHILD' },
    { id: 'P-703', featureCode: 'ERASURE_REQUEST', action: 'CREATE', scope: 'OWN' },
  ],
  OBSERVER: [{ id: 'P-801', featureCode: 'DASHBOARD', action: 'READ', scope: 'LIMITED' }],
}

export const extraAuditLogs = [
  { id: 'LOG-9077', actor: 'Admin System', action: 'UPDATE', entity: 'RolePermission #SALES_STAFF', time: '29/06/2026 17:22' },
  { id: 'LOG-9076', actor: 'Phạm Quang Huy', action: 'CREATE', entity: 'Contract #CTR-329', time: '29/06/2026 10:05' },
  { id: 'LOG-9075', actor: 'Vũ Kim Ngân', action: 'CREATE', entity: 'BookingRequest #BK-2605', time: '28/06/2026 15:47' },
  { id: 'LOG-9074', actor: 'Hoàng Bảo Châu', action: 'LOGIN', entity: 'Session', time: '28/06/2026 08:30' },
  { id: 'LOG-9073', actor: 'Admin System', action: 'SUSPEND', entity: 'Account #ACC-007', time: '27/06/2026 14:12' },
  { id: 'LOG-9072', actor: 'Đặng Thị Hòa', action: 'UPDATE', entity: 'OperationPlan #OP-117', time: '27/06/2026 09:40' },
  { id: 'LOG-9071', actor: 'Admin System', action: 'DELETE', entity: 'ErasureRequest #ER-004', time: '26/06/2026 11:18' },
]

export const allAuditLogs = [...auditLogs, ...extraAuditLogs]

export const erasureRequests: {
  id: string
  parentName: string
  parentEmail: string
  studentName: string
  requestedAt: string
  status: 'PENDING' | 'APPROVED' | 'REJECTED'
  note: string
}[] = [
  {
    id: 'ER-001',
    parentName: 'Vũ Anh Dũng',
    parentEmail: 'dung.vu@gmail.com',
    studentName: 'Vũ Bảo Ngọc (Lớp 5A)',
    requestedAt: '25/06/2026',
    status: 'PENDING',
    note: 'Yêu cầu xoá tài khoản phụ huynh và toàn bộ dữ liệu vị trí đã thu thập.',
  },
  {
    id: 'ER-002',
    parentName: 'Nguyễn Thị Lan Anh',
    parentEmail: 'lananh.nguyen@gmail.com',
    studentName: 'Nguyễn Gia Bảo (Lớp 8B)',
    requestedAt: '20/06/2026',
    status: 'APPROVED',
    note: 'Đã xoá tài khoản phụ huynh và liên kết phụ huynh - học sinh. Roster nhà trường được giữ nguyên.',
  },
  {
    id: 'ER-003',
    parentName: 'Bùi Quốc Việt',
    parentEmail: 'viet.bui@gmail.com',
    studentName: 'Bùi Minh Anh (Lớp 3C)',
    requestedAt: '15/06/2026',
    status: 'REJECTED',
    note: 'Từ chối do tài khoản đang liên kết với tour chưa hoàn thành, yêu cầu gửi lại sau khi tour kết thúc.',
  },
]

export const notificationPolicies = [
  {
    id: 'NP-01',
    eventType: 'Sự cố khẩn cấp (Incident CRITICAL)',
    priority: 'CRITICAL',
    channels: { push: true, email: true, sms: true },
    retryLimit: 5,
    escalationMinutes: 2,
  },
  {
    id: 'NP-02',
    eventType: 'Học sinh vắng mặt điểm danh (Absence)',
    priority: 'HIGH',
    channels: { push: true, email: true, sms: false },
    retryLimit: 3,
    escalationMinutes: 10,
  },
  {
    id: 'NP-03',
    eventType: 'Đề xuất/hợp đồng cần duyệt',
    priority: 'MEDIUM',
    channels: { push: true, email: true, sms: false },
    retryLimit: 2,
    escalationMinutes: 30,
  },
  {
    id: 'NP-04',
    eventType: 'Media mới chờ kiểm duyệt',
    priority: 'LOW',
    channels: { push: false, email: true, sms: false },
    retryLimit: 1,
    escalationMinutes: 60,
  },
  {
    id: 'NP-05',
    eventType: 'Tour sắp khởi hành (nhắc lịch)',
    priority: 'MEDIUM',
    channels: { push: true, email: false, sms: false },
    retryLimit: 2,
    escalationMinutes: 30,
  },
]

export const retentionCategories: {
  id: string
  category: string
  description: string
  retentionDays: number
  action: 'HARD_DELETE' | 'ANONYMIZE' | 'ARCHIVE'
}[] = [
  { id: 'RET-01', category: 'Lịch sử tour (Tour history)', description: 'Thông tin booking, hợp đồng, kế hoạch vận hành đã hoàn tất.', retentionDays: 1825, action: 'ARCHIVE' },
  { id: 'RET-02', category: 'Vị trí / Telemetry', description: 'Dữ liệu định vị xe và thiết bị đeo học sinh.', retentionDays: 90, action: 'HARD_DELETE' },
  { id: 'RET-03', category: 'Livestream', description: 'Bản ghi livestream trong suốt chuyến đi.', retentionDays: 30, action: 'HARD_DELETE' },
  { id: 'RET-04', category: 'Media (ảnh/video)', description: 'Ảnh, video do giáo viên/HDV/phụ huynh tải lên.', retentionDays: 365, action: 'ARCHIVE' },
  { id: 'RET-05', category: 'Sự cố (Incidents)', description: 'Báo cáo sự cố an toàn, hồ sơ xử lý liên quan.', retentionDays: 1095, action: 'ARCHIVE' },
  { id: 'RET-06', category: 'Audit logs', description: 'Nhật ký thao tác toàn hệ thống.', retentionDays: 2555, action: 'ARCHIVE' },
  { id: 'RET-07', category: 'Face enrollment', description: 'Dữ liệu sinh trắc học khuôn mặt phục vụ điểm danh.', retentionDays: 180, action: 'ANONYMIZE' },
]
