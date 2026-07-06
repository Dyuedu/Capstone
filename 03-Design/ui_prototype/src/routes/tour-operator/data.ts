// Local mock data extensions for Tour Operator Staff screens.
// Re-exports shared mock data plus additional fields specific to operation planning.
import { vehicles, guides, trackers, tourInstances, students, mediaQueue } from '../../shared/data/mockData'

export { vehicles, guides, trackers, tourInstances, students, mediaQueue }

export type Checkpoint = {
  id: string
  order: number
  type: 'DEPARTURE' | 'ACTIVITY' | 'MEAL' | 'REST' | 'RETURN'
  destination: string
  arrival: string
  departure: string
}

export const itineraryByTour: Record<string, Checkpoint[]> = {
  'TI-1801': [
    { id: 'CP-01', order: 1, type: 'DEPARTURE', destination: 'THCS Nguyễn Trãi (điểm tập trung)', arrival: '06:00', departure: '06:30' },
    { id: 'CP-02', order: 2, type: 'ACTIVITY', destination: 'Vườn quốc gia Cúc Phương - Khu trung tâm cứu hộ', arrival: '09:00', departure: '11:00' },
    { id: 'CP-03', order: 3, type: 'MEAL', destination: 'Nhà hàng Sinh thái Cúc Phương', arrival: '11:15', departure: '12:15' },
    { id: 'CP-04', order: 4, type: 'ACTIVITY', destination: 'Đường mòn khám phá rừng nguyên sinh', arrival: '12:45', departure: '15:00' },
    { id: 'CP-05', order: 5, type: 'REST', destination: 'Khu vực nghỉ chân hồ Mạc', arrival: '15:10', departure: '15:40' },
    { id: 'CP-06', order: 6, type: 'RETURN', destination: 'THCS Nguyễn Trãi (điểm trả HS)', arrival: '18:30', departure: '18:30' },
  ],
  'TI-1804': [
    { id: 'CP-11', order: 1, type: 'DEPARTURE', destination: 'THPT Chu Văn An (điểm tập trung)', arrival: '05:30', departure: '06:00' },
    { id: 'CP-12', order: 2, type: 'ACTIVITY', destination: 'Trại kỹ năng sinh tồn Ba Vì - Khu huấn luyện', arrival: '08:30', departure: '11:30' },
  ],
}

export type PlanStep = {
  key: 'itinerary' | 'vehicle' | 'guide' | 'tracker' | 'individualTracker' | 'attendance'
  label: string
  description: string
  path: string
  done: boolean
}

export function getPlanSteps(tourId: string): PlanStep[] {
  const base = `/tour-operator/tours/${tourId}/plan`
  return [
    { key: 'itinerary', label: 'Lịch trình checkpoint', description: 'Danh sách điểm dừng, giờ đến/đi', path: `${base}/itinerary`, done: !!itineraryByTour[tourId]?.length },
    { key: 'vehicle', label: 'Phân công xe', description: 'Chọn xe và tài xế phù hợp sức chứa', path: `${base}/vehicle`, done: true },
    { key: 'guide', label: 'Phân công hướng dẫn viên', description: 'Gán HDV cho từng xe/nhóm', path: `${base}/guide`, done: true },
    { key: 'tracker', label: 'Gán tracker cho xe', description: 'Thiết bị định vị GPS gắn trên xe', path: `${base}/tracker`, done: false },
    { key: 'individualTracker', label: 'Tracker cá nhân', description: 'Tracker riêng cho HS cần giám sát cao', path: `${base}/individual-tracker`, done: false },
    { key: 'attendance', label: 'Danh sách điểm danh', description: 'Roster học sinh tham gia tour', path: `${base}/attendance`, done: true },
  ]
}

export const emergencyContacts = [
  { id: 'EC-01', name: 'Nguyễn Thị Lan', role: 'Y tá đồng hành', phone: '0912 345 678' },
  { id: 'EC-02', name: 'Đường dây nóng VentourKids', role: 'Tổng đài hỗ trợ khẩn cấp', phone: '1900 6868' },
]

export const highSupervisionStudents = [
  { id: 'HS-0003', name: 'Lê Gia Hân', class: '5A1', reason: 'Tiền sử dị ứng nặng, cần theo dõi sát', authorized: true },
  { id: 'HS-0006', name: 'Đỗ Anh Tuấn', class: '5A2', reason: 'Từng có hành vi tách đoàn ở chuyến trước', authorized: false },
]

export const revisionNotes = [
  {
    id: 'RV-01',
    from: 'Phạm Quang Huy (Tour Manager)',
    time: '02/07/2026 08:40',
    note: 'Chưa gán hướng dẫn viên dự phòng. Bổ sung số điện thoại liên hệ khẩn cấp cho từng xe trước khi gửi lại.',
  },
]

export const checkpointAttendance = [
  { checkpoint: 'CP-01 · Điểm tập trung', present: 84, absent: 0, total: 84 },
  { checkpoint: 'CP-02 · Trung tâm cứu hộ', present: 83, absent: 1, total: 84 },
  { checkpoint: 'CP-03 · Nhà hàng sinh thái', present: 84, absent: 0, total: 84 },
]

export const liveAlerts = [
  { id: 'AL-01', level: 'warning', message: 'Xe 30F-882.15 chậm 12 phút so với lịch trình tại CP-03', time: '11:27' },
  { id: 'AL-02', level: 'info', message: 'Đã điểm danh xong tại CP-02, sĩ số khớp 83/84', time: '10:58' },
]

export const trackerSummary = [
  { id: 'TRK-014', target: 'Xe 30F-882.15', battery: 88, lastPing: '11:30 hôm nay', status: 'ONLINE' },
  { id: 'TRK-027', target: 'HS Lê Gia Hân', battery: 42, lastPing: '11:29 hôm nay', status: 'ONLINE' },
]

export const checklistResults = [
  { item: 'Điểm danh đầy đủ tại mọi checkpoint', result: 'Đạt' },
  { item: 'Không có sự cố nghiêm trọng chưa xử lý', result: 'Đạt' },
  { item: 'Tracker hoạt động liên tục toàn tuyến', result: 'Đạt (1 lần mất tín hiệu 3 phút)' },
]
