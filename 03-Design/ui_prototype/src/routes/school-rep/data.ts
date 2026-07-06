// Local mock data extensions for School Representative screens.
// Re-exports shared mock data plus School-Rep-specific fields not present in the shared file.
import { bookings, tourPackages } from '../../shared/data/mockData'

export { bookings, tourPackages }

export const MY_SCHOOL = 'THCS Nguyễn Trãi'

// Bookings created by / belonging to the logged-in school representative's school.
export const myBookings = bookings.filter((b) => b.school === MY_SCHOOL)

// Tour packages are all treated as PUBLISHED in this mock dataset (BR-04: only published tours browsable).
export const publishedTourPackages = tourPackages.map((t) => ({ ...t, status: 'PUBLISHED' as const }))

// Roster upload/validation mock result for SCH-08.
export const rosterValidationResult = {
  fileName: 'danh_sach_hoc_sinh_5A1_5A2.xlsx',
  uploadedAt: '01/07/2026 10:24',
  totalRows: 86,
  validRows: 84,
  flaggedRows: [
    { row: 23, id: 'HS-0103', name: 'Nguyễn Thị Mai', error: 'Thiếu số điện thoại phụ huynh' },
    { row: 57, id: 'HS-0137', name: 'Lê Văn Đức', error: 'Trùng mã học sinh với dòng 12' },
  ],
}

// Proposal detail mock for SCH-09 / SCH-10 (keyed by booking id BK-2601).
export const proposal = {
  id: 'PRO-2601',
  bookingId: 'BK-2601',
  pricePerStudent: '1.250.000đ',
  deposit: '30%',
  paymentDeadline: '01/08/2026',
  validUntil: '08/07/2026',
  paymentTerms:
    'Đặt cọc 30% trong vòng 3 ngày sau khi chấp nhận đề xuất, phần còn lại thanh toán trước ngày khởi hành 7 ngày.',
  sentAt: '01/07/2026',
  sentBy: 'Trần Minh Hải',
  status: 'PROPOSAL_SENT' as const,
}

// Operation plan mock for SCH-12 / SCH-13 (keyed by booking id BK-2604, status CONFIRMED).
export const operationPlan = {
  id: 'OP-118',
  bookingId: 'BK-2604',
  itinerary: [
    { time: '06:30', activity: 'Tập trung tại trường, điểm danh, lên xe' },
    { time: '08:00', activity: 'Tham quan Hoàng thành Thăng Long, thuyết minh khu di tích' },
    { time: '10:30', activity: 'Trải nghiệm hoạt động "Em làm nhà khảo cổ"' },
    { time: '11:30', activity: 'Ăn trưa tại khu vực sân vườn' },
    { time: '13:30', activity: 'Tham quan Bảo tàng, chụp ảnh lưu niệm' },
    { time: '15:00', activity: 'Lên xe về trường, kết thúc chương trình' },
  ],
  vehicle: { plate: '30F-882.15', type: 'Xe 45 chỗ', provider: 'Công ty Vận tải Hà Thành' },
  guide: { name: 'Nguyễn Văn Long', phone: '090 123 4567', experience: '6 năm' },
  operator: 'Đặng Thị Hòa',
  studentCountLocked: false,
  expectedStudents: 130,
}

// Teacher account requests for SCH-11.
export const teacherAccountRequests = [
  { id: 'TAR-01', name: 'Nguyễn Thị Hạnh', email: 'hanh.nguyen@nguyentrai.edu.vn', class: '5A1', status: 'ACTIVE', requestedAt: '15/06/2026' },
  { id: 'TAR-02', name: 'Phạm Văn Long', email: 'long.pham@nguyentrai.edu.vn', class: '5A2', status: 'PENDING', requestedAt: '28/06/2026' },
]

// Notifications for SCH-15 — deliberately non-empty to demonstrate normal state;
// EmptyState is demonstrated on the roster/teacher-account screens instead where applicable.
export const notifications = [
  { id: 'NT-01', title: 'Đề xuất mới cho booking BK-2601 đã được gửi', time: '2 giờ trước', type: 'PROPOSAL' },
  { id: 'NT-02', title: 'Kế hoạch vận hành cho BK-2604 đã sẵn sàng để xem', time: 'Hôm qua', type: 'PLAN' },
  { id: 'NT-03', title: 'Yêu cầu tài khoản giáo viên Phạm Văn Long đang chờ duyệt', time: '2 ngày trước', type: 'ACCOUNT' },
]
