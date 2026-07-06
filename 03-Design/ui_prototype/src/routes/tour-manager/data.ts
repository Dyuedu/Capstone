// Local mock data extensions for Tour Manager screens.
// Re-exports shared mock data and adds TM-specific fields (contracts, plans, providers, ops staff...).
export {
  bookings,
  tourInstances,
  students,
  vehicles,
  guides,
  trackers,
  incidents,
  accounts,
  auditLogs,
  mediaQueue,
} from '../../shared/data/mockData'

// Contracts awaiting / already through Tour Manager review.
// Mapped 1:1 from bookings that have reached the contract stage.
export const contracts = [
  {
    id: 'CTR-330',
    bookingId: 'BK-2603',
    school: 'THPT Chu Văn An',
    tour: 'Trại hè kỹ năng sinh tồn Ba Vì',
    students: 60,
    fileName: 'Hop_dong_BK-2603.pdf',
    fileSize: '1.4 MB',
    uploadedBy: 'Trần Minh Hải',
    uploadedAt: '28/06/2026',
    status: 'CONTRACT_UPLOADED',
    proposalAccepted: true,
  },
  {
    id: 'CTR-318',
    bookingId: 'BK-2604',
    school: 'Tiểu học Lê Quý Đôn',
    tour: 'Về nguồn Hoàng thành Thăng Long',
    students: 130,
    fileName: 'Hop_dong_BK-2604.pdf',
    fileSize: '980 KB',
    uploadedBy: 'Ngô Thu Trang',
    uploadedAt: '03/06/2026',
    status: 'APPROVED',
    proposalAccepted: true,
  },
  {
    id: 'CTR-305',
    bookingId: 'BK-2605',
    school: 'THCS Cầu Giấy',
    tour: 'Tham quan Bảo tàng Dân tộc học',
    students: 96,
    fileName: 'Hop_dong_BK-2605.pdf',
    fileSize: '1.1 MB',
    uploadedBy: 'Phạm Đức Anh',
    uploadedAt: '12/05/2026',
    status: 'APPROVED',
    proposalAccepted: true,
  },
]

// Transport providers, grouped from `vehicles` (provider field) with contact info.
export const transportProviders = [
  {
    id: 'TRP-01',
    name: 'Công ty Vận tải Hà Thành',
    contact: 'Nguyễn Hữu Phát',
    phone: '024 3822 1190',
    email: 'lienhe@hathanhtransport.vn',
    address: '158 Nguyễn Trãi, Thanh Xuân, Hà Nội',
    status: 'ACTIVE',
    vehicleCount: 2,
  },
  {
    id: 'TRP-02',
    name: 'Bảo Yến Transport',
    contact: 'Lâm Bảo Yến',
    phone: '024 3776 4420',
    email: 'contact@baoyentransport.vn',
    address: '45 Trần Duy Hưng, Cầu Giấy, Hà Nội',
    status: 'ACTIVE',
    vehicleCount: 1,
  },
  {
    id: 'TRP-03',
    name: 'Phúc Long Travel & Transport',
    contact: 'Đỗ Thành Phúc',
    phone: '024 3555 9981',
    email: 'ops@phuclongtravel.vn',
    address: '22 Láng Hạ, Ba Đình, Hà Nội',
    status: 'INACTIVE',
    vehicleCount: 0,
  },
]

// Destination partners.
export const destinationPartners = [
  {
    id: 'DES-01',
    name: 'Ban Quản lý Làng gốm Bát Tràng',
    location: 'Bát Tràng, Gia Lâm, Hà Nội',
    contact: 'Trần Văn Kiên — 090 555 1122',
    email: 'lienhe@battrangvillage.vn',
    activeTours: 3,
    status: 'ACTIVE',
  },
  {
    id: 'DES-02',
    name: 'Vườn quốc gia Cúc Phương',
    location: 'Nho Quan, Ninh Bình',
    contact: 'Phạm Thị Ngọc — 091 666 2233',
    email: 'dulich@cucphuongnp.vn',
    activeTours: 2,
    status: 'ACTIVE',
  },
  {
    id: 'DES-03',
    name: 'Trung tâm Bảo tồn Di sản Hoàng thành Thăng Long',
    location: 'Ba Đình, Hà Nội',
    contact: 'Vũ Đình Long — 098 777 3344',
    email: 'giaoduc@hoangthanhthanglong.vn',
    activeTours: 1,
    status: 'ACTIVE',
  },
  {
    id: 'DES-04',
    name: 'Khu sinh thái Đồng Xanh Farm',
    location: 'Lương Sơn, Hòa Bình',
    contact: 'Nguyễn Thu Hiền — 097 888 4455',
    email: 'info@dongxanhfarm.vn',
    activeTours: 0,
    status: 'INACTIVE',
  },
]

// Tour Operator Staff candidates for TM-09 assignment (subset of accounts with role TOUR_OPERATOR).
export const operatorStaff = [
  { id: 'ACC-003', name: 'Lê Văn Sơn', activeTours: 1, phone: '090 234 1188' },
  { id: 'ACC-004', name: 'Đặng Thị Hòa', activeTours: 2, phone: '091 345 2299' },
]

// Operation plans submitted by Tour Operator Staff, linked to tourInstances.
export const operationPlans = [
  {
    id: 'OP-118',
    tourInstanceId: 'TI-1804',
    tour: 'Trại hè kỹ năng sinh tồn Ba Vì',
    school: 'THPT Chu Văn An',
    submittedBy: 'Lê Văn Sơn',
    submittedAt: '30/06/2026 11:02',
    status: 'SUBMITTED',
    vehicle: 'Xe 45 chỗ · 30F-882.15 · Công ty Vận tải Hà Thành',
    guide: 'Bùi Quốc Việt (8 năm kinh nghiệm)',
    tracker: 'TRK-014 (gắn trên xe), 3 tracker cá nhân dự phòng',
    students: 60,
    itinerary: [
      { time: '06:30', item: 'Tập trung điểm danh tại trường, kiểm tra sĩ số' },
      { time: '07:00', item: 'Khởi hành đi Ba Vì' },
      { time: '09:30', item: 'Checkpoint 1: Đến khu trại, chia đội hình' },
      { time: '10:00 - 16:00', item: 'Hoạt động kỹ năng sinh tồn theo trạm' },
      { time: '17:30', item: 'Checkpoint 2: Điểm danh cuối ngày, lên xe về' },
      { time: '19:30', item: 'Về đến trường, bàn giao học sinh cho phụ huynh' },
    ],
    checklist: [
      { label: 'Danh sách học sinh đã khớp với booking', done: true },
      { label: 'Phương tiện đã kiểm tra kỹ thuật', done: true },
      { label: 'Hướng dẫn viên xác nhận tham gia', done: true },
      { label: 'Thiết bị định vị đã test tín hiệu', done: false },
      { label: 'Phương án y tế/sơ cứu đã chuẩn bị', done: true },
    ],
  },
  {
    id: 'OP-121',
    tourInstanceId: 'TI-1801',
    tour: 'Khám phá Vườn quốc gia Cúc Phương',
    school: 'THCS Nguyễn Trãi',
    submittedBy: 'Lê Văn Sơn',
    submittedAt: '29/06/2026 15:40',
    status: 'SUBMITTED',
    vehicle: 'Xe 29 chỗ · 29B-556.02 · Công ty Vận tải Hà Thành',
    guide: 'Trịnh Thu Hà (3 năm kinh nghiệm)',
    tracker: 'TRK-009 (gắn trên xe), 2 tracker cá nhân dự phòng',
    students: 84,
    itinerary: [
      { time: '06:00', item: 'Tập trung điểm danh tại trường' },
      { time: '06:30', item: 'Khởi hành đi Ninh Bình' },
      { time: '09:00', item: 'Checkpoint 1: Đến cổng Vườn quốc gia' },
      { time: '09:30 - 15:30', item: 'Tham quan, hoạt động trải nghiệm rừng' },
      { time: '16:00', item: 'Checkpoint 2: Điểm danh, lên xe về' },
      { time: '19:00', item: 'Về đến trường' },
    ],
    checklist: [
      { label: 'Danh sách học sinh đã khớp với booking', done: true },
      { label: 'Phương tiện đã kiểm tra kỹ thuật', done: true },
      { label: 'Hướng dẫn viên xác nhận tham gia', done: false },
      { label: 'Thiết bị định vị đã test tín hiệu', done: false },
      { label: 'Phương án y tế/sơ cứu đã chuẩn bị', done: true },
    ],
  },
  {
    id: 'OP-098',
    tourInstanceId: 'TI-1802',
    tour: 'Về nguồn Hoàng thành Thăng Long',
    school: 'Tiểu học Lê Quý Đôn',
    submittedBy: 'Đặng Thị Hòa',
    submittedAt: '01/07/2026 08:20',
    status: 'APPROVED',
    vehicle: 'Xe 45 chỗ · 30F-882.15 · Công ty Vận tải Hà Thành',
    guide: 'Nguyễn Văn Long (6 năm kinh nghiệm)',
    tracker: 'TRK-014 (xe), TRK-027 (HS Lê Gia Hân)',
    students: 130,
    itinerary: [
      { time: '07:00', item: 'Tập trung điểm danh tại trường' },
      { time: '07:30', item: 'Khởi hành đi Hoàng thành Thăng Long' },
      { time: '08:30', item: 'Checkpoint 1: Cổng chính Hoàng thành' },
      { time: '08:30 - 11:30', item: 'Tham quan di tích, hoạt động giáo dục' },
      { time: '12:00', item: 'Checkpoint 2: Ăn trưa, điểm danh' },
      { time: '14:00', item: 'Về đến trường' },
    ],
    checklist: [
      { label: 'Danh sách học sinh đã khớp với booking', done: true },
      { label: 'Phương tiện đã kiểm tra kỹ thuật', done: true },
      { label: 'Hướng dẫn viên xác nhận tham gia', done: true },
      { label: 'Thiết bị định vị đã test tín hiệu', done: true },
      { label: 'Phương án y tế/sơ cứu đã chuẩn bị', done: true },
    ],
  },
]

// Checkpoint attendance for the Live Operations Dashboard (TI-1802, currently LIVE).
export const liveCheckpoints = [
  { id: 'CP-1', name: 'Xuất phát tại trường', time: '07:30', present: 130, total: 130, status: 'DONE' },
  { id: 'CP-2', name: 'Checkpoint 1 - Cổng chính Hoàng thành', time: '08:30', present: 129, total: 130, status: 'DONE' },
  { id: 'CP-3', name: 'Checkpoint 2 - Khu ăn trưa', time: '12:00', present: 128, total: 130, status: 'IN_PROGRESS' },
  { id: 'CP-4', name: 'Tập trung ra về', time: '14:00', present: 0, total: 130, status: 'PENDING' },
]

// Live vehicle positions for the map placeholder panel.
export const livePositions = [
  { id: 'VH-01', label: 'Xe 30F-882.15', top: '38%', left: '52%', status: 'ONLINE' },
  { id: 'VH-02', label: 'Xe 29B-556.02', top: '64%', left: '28%', status: 'ONLINE' },
]

// Resolution / escalation log entries for incidents (TM-14).
export const incidentTimelines: Record<string, { time: string; label: string }[]> = {
  'INC-501': [
    { time: '09:42', label: 'Sự cố được hướng dẫn viên Nguyễn Văn Long báo cáo' },
    { time: '09:45', label: 'Tour Manager acknowledge sự cố' },
    { time: '09:50', label: 'Hệ thống tự động nâng mức độ nghiêm trọng (BR-43)' },
  ],
  'INC-502': [
    { time: '10:05', label: 'Hướng dẫn viên báo cáo học sinh khó chịu, đau bụng nhẹ' },
    { time: '10:10', label: 'Tour Manager acknowledge sự cố' },
    { time: '10:35', label: 'Đã xử lý, học sinh ổn định trở lại' },
  ],
  'INC-498': [
    { time: '14:20', label: 'Hướng dẫn viên ghi nhận học sinh tranh cãi nhỏ tại sảnh' },
    { time: '14:25', label: 'Tour Manager acknowledge và nhắc nhở tại chỗ' },
    { time: '14:40', label: 'Đã giải quyết ổn thoả' },
  ],
}

// Notification center items (TM-16). CRITICAL surfaced first in UI.
export const notifications = [
  {
    id: 'NOTI-901',
    severity: 'CRITICAL',
    title: 'Học sinh mất tích tại Checkpoint 2 - Hoàng thành Thăng Long (INC-501)',
    time: '2 phút trước',
    link: '/tour-manager/incidents/INC-501',
  },
  {
    id: 'NOTI-900',
    severity: 'HIGH',
    title: 'Kế hoạch vận hành OP-118 cần duyệt trước 08:00 ngày mai',
    time: '25 phút trước',
    link: '/tour-manager/plans/OP-118',
  },
  {
    id: 'NOTI-899',
    severity: 'MEDIUM',
    title: 'Hợp đồng CTR-330 (THPT Chu Văn An) vừa được upload, chờ duyệt',
    time: '1 giờ trước',
    link: '/tour-manager/contracts/CTR-330',
  },
  {
    id: 'NOTI-898',
    severity: 'LOW',
    title: 'Tracker TRK-009 pin yếu (12%) trên xe 29B-556.02',
    time: '3 giờ trước',
    link: '/tour-manager/live',
  },
  {
    id: 'NOTI-897',
    severity: 'MEDIUM',
    title: 'Báo cáo vận hành cho TI-1803 đã sẵn sàng',
    time: 'Hôm qua',
    link: '/tour-manager/reports/TI-1803',
  },
]

// Post-tour operation report data (TM-15), only meaningful for COMPLETED tours (TI-1803).
export const operationReports: Record<
  string,
  {
    tourInstanceId: string
    generatedAt: string
    attendance: { checkpoint: string; present: number; total: number }[]
    incidentIds: string[]
    trackerSummary: { deviceCode: string; target: string; note: string }[]
    checklistResults: { label: string; done: boolean }[]
    mediaCount: number
  }
> = {
  'TI-1803': {
    tourInstanceId: 'TI-1803',
    generatedAt: '11/06/2026 08:00',
    attendance: [
      { checkpoint: 'Xuất phát tại trường', present: 96, total: 96 },
      { checkpoint: 'Checkpoint 1 - Sảnh chính bảo tàng', present: 96, total: 96 },
      { checkpoint: 'Checkpoint 2 - Khu trưng bày ngoài trời', present: 95, total: 96 },
      { checkpoint: 'Tập trung ra về', present: 96, total: 96 },
    ],
    incidentIds: ['INC-498'],
    trackerSummary: [
      { deviceCode: 'VTK-A014', target: 'Xe 30F-882.15', note: 'Hoạt động ổn định suốt hành trình' },
      { deviceCode: 'VTK-A027', target: 'HS Lê Gia Hân', note: 'Pin tụt còn 42% cuối chuyến, đã thu hồi sạc' },
    ],
    checklistResults: [
      { label: 'Điểm danh đầy đủ tại mọi checkpoint', done: true },
      { label: 'Không có sự cố nghiêm trọng (CRITICAL/HIGH)', done: true },
      { label: 'Phương tiện vận hành đúng lịch trình', done: true },
      { label: 'Bàn giao học sinh đầy đủ cho phụ huynh', done: true },
    ],
    mediaCount: 18,
  },
}
