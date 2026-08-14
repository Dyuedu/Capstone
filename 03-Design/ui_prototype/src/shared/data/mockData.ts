export const tourPackages = [
  {
    id: 'TP-01',
    name: 'Làng gốm Bát Tràng & Trải nghiệm nghề truyền thống',
    grade: 'Khối 3 - 5',
    days: 1,
    price: '450.000đ / học sinh',
    capacity: 120,
    destination: 'Bát Tràng, Hà Nội',
    image: 'https://images.unsplash.com/photo-1528117411550-a4fd5f523fdf?auto=format&fit=crop&w=1200&q=80',
  },
  {
    id: 'TP-02',
    name: 'Khám phá Vườn quốc gia Cúc Phương',
    grade: 'Khối 6 - 9',
    days: 2,
    price: '1.250.000đ / học sinh',
    capacity: 90,
    destination: 'Ninh Bình',
    image: 'https://images.unsplash.com/photo-1441974231531-c6227db76b6e?auto=format&fit=crop&w=1200&q=80',
  },
  {
    id: 'TP-03',
    name: 'Về nguồn Hoàng thành Thăng Long',
    grade: 'Khối 4 - 8',
    days: 1,
    price: '380.000đ / học sinh',
    capacity: 150,
    destination: 'Hà Nội',
    image: 'https://images.unsplash.com/photo-1555921015-5532091f6026?auto=format&fit=crop&w=1200&q=80',
  },
  {
    id: 'TP-04',
    name: 'Trại hè kỹ năng sinh tồn Ba Vì',
    grade: 'Khối 6 - 12',
    days: 3,
    price: '2.100.000đ / học sinh',
    capacity: 80,
    destination: 'Ba Vì, Hà Nội',
    image: 'https://images.unsplash.com/photo-1504280390367-361c6d9f38f4?auto=format&fit=crop&w=1200&q=80',
  },
  {
    id: 'TP-05',
    name: 'Tham quan Bảo tàng Dân tộc học',
    grade: 'Khối 1 - 5',
    days: 1,
    price: '220.000đ / học sinh',
    capacity: 200,
    destination: 'Hà Nội',
    image: 'https://images.unsplash.com/photo-1582034986517-30d163aa1da9?auto=format&fit=crop&w=1200&q=80',
  },
  {
    id: 'TP-06',
    name: 'Trải nghiệm nông trại hữu cơ Đồng Xanh',
    grade: 'Khối 1 - 4',
    days: 1,
    price: '310.000đ / học sinh',
    capacity: 140,
    destination: 'Hòa Bình',
    image: 'https://images.unsplash.com/photo-1500595046743-cd271d694d30?auto=format&fit=crop&w=1200&q=80',
  },
]

export const schools = [
  'THCS Nguyễn Trãi',
  'Tiểu học Kim Đồng',
  'THPT Chu Văn An',
  'Tiểu học Lê Quý Đôn',
  'THCS Cầu Giấy',
  'THPT Việt Đức',
]

export const bookings = [
  {
    id: 'BK-2601',
    school: 'THCS Nguyễn Trãi',
    tour: 'Khám phá Vườn quốc gia Cúc Phương',
    students: 84,
    date: '18/08/2026',
    status: 'PROPOSAL_SENT',
    sales: 'Trần Minh Hải',
    createdAt: '01/07/2026',
  },
  {
    id: 'BK-2602',
    school: 'Tiểu học Kim Đồng',
    tour: 'Làng gốm Bát Tràng & Trải nghiệm nghề truyền thống',
    students: 112,
    date: '25/08/2026',
    status: 'IN_CONSULTATION',
    sales: 'Ngô Thu Trang',
    createdAt: '28/06/2026',
  },
  {
    id: 'BK-2603',
    school: 'THPT Chu Văn An',
    tour: 'Trại hè kỹ năng sinh tồn Ba Vì',
    students: 60,
    date: '02/09/2026',
    status: 'CONTRACT_UPLOADED',
    sales: 'Trần Minh Hải',
    createdAt: '20/06/2026',
  },
  {
    id: 'BK-2604',
    school: 'Tiểu học Lê Quý Đôn',
    tour: 'Về nguồn Hoàng thành Thăng Long',
    students: 130,
    date: '05/07/2026',
    status: 'CONFIRMED',
    sales: 'Ngô Thu Trang',
    createdAt: '02/06/2026',
  },
  {
    id: 'BK-2605',
    school: 'THCS Cầu Giấy',
    tour: 'Tham quan Bảo tàng Dân tộc học',
    students: 96,
    date: '10/06/2026',
    status: 'COMPLETED',
    sales: 'Phạm Đức Anh',
    createdAt: '10/05/2026',
  },
  {
    id: 'BK-2606',
    school: 'THPT Việt Đức',
    tour: 'Trải nghiệm nông trại hữu cơ Đồng Xanh',
    students: 70,
    date: '15/07/2026',
    status: 'PENDING',
    sales: 'Phạm Đức Anh',
    createdAt: '30/06/2026',
  },
]

export const tourInstances = [
  {
    id: 'TI-1801',
    tour: 'Khám phá Vườn quốc gia Cúc Phương',
    school: 'THCS Nguyễn Trãi',
    date: '18/08/2026',
    students: 84,
    status: 'CONFIRMED',
    operator: 'Lê Văn Sơn',
  },
  {
    id: 'TI-1802',
    tour: 'Về nguồn Hoàng thành Thăng Long',
    school: 'Tiểu học Lê Quý Đôn',
    date: '05/07/2026',
    students: 130,
    status: 'LIVE',
    operator: 'Đặng Thị Hòa',
  },
  {
    id: 'TI-1803',
    tour: 'Tham quan Bảo tàng Dân tộc học',
    school: 'THCS Cầu Giấy',
    date: '10/06/2026',
    students: 96,
    status: 'COMPLETED',
    operator: 'Đặng Thị Hòa',
  },
  {
    id: 'TI-1804',
    tour: 'Trại hè kỹ năng sinh tồn Ba Vì',
    school: 'THPT Chu Văn An',
    date: '02/09/2026',
    students: 60,
    status: 'READY',
    operator: 'Lê Văn Sơn',
  },
]

export const students = [
  { id: 'HS-0001', name: 'Nguyễn Minh Khang', class: '5A1', school: 'THCS Nguyễn Trãi', face: 'ENROLLED', medical: true },
  { id: 'HS-0002', name: 'Trần Bảo An', class: '5A1', school: 'THCS Nguyễn Trãi', face: 'ENROLLED', medical: false },
  { id: 'HS-0003', name: 'Lê Gia Hân', class: '5A1', school: 'THCS Nguyễn Trãi', face: 'NOT_ENROLLED', medical: true },
  { id: 'HS-0004', name: 'Phạm Nhật Minh', class: '5A2', school: 'THCS Nguyễn Trãi', face: 'ENROLLED', medical: false },
  { id: 'HS-0005', name: 'Vũ Thảo Vy', class: '5A2', school: 'THCS Nguyễn Trãi', face: 'ENROLLED', medical: false },
  { id: 'HS-0006', name: 'Đỗ Anh Tuấn', class: '5A2', school: 'THCS Nguyễn Trãi', face: 'NOT_ENROLLED', medical: false },
]

export const vehicles = [
  { id: 'VH-01', plate: '30F-882.15', type: 'Xe 45 chỗ', provider: 'Công ty Vận tải Hà Thành', capacity: 45, status: 'AVAILABLE' },
  { id: 'VH-02', plate: '29B-556.02', type: 'Xe 29 chỗ', provider: 'Công ty Vận tải Hà Thành', capacity: 29, status: 'ASSIGNED' },
  { id: 'VH-03', plate: '30G-114.78', type: 'Xe 45 chỗ', provider: 'Bảo Yến Transport', capacity: 45, status: 'MAINTENANCE' },
]

export const guides = [
  { id: 'GD-01', name: 'Nguyễn Văn Long', phone: '090 123 4567', experience: '6 năm', status: 'AVAILABLE' },
  { id: 'GD-02', name: 'Trịnh Thu Hà', phone: '091 234 5678', experience: '3 năm', status: 'ASSIGNED' },
  { id: 'GD-03', name: 'Bùi Quốc Việt', phone: '098 345 6789', experience: '8 năm', status: 'AVAILABLE' },
]

export const trackers = [
  { id: 'TRK-014', deviceCode: 'VTK-A014', target: 'Xe 30F-882.15', battery: 88, status: 'ONLINE' },
  { id: 'TRK-027', deviceCode: 'VTK-A027', target: 'HS Lê Gia Hân', battery: 42, status: 'ONLINE' },
  { id: 'TRK-031', deviceCode: 'VTK-A031', target: 'Chưa gán', battery: 100, status: 'AVAILABLE' },
  { id: 'TRK-009', deviceCode: 'VTK-A009', target: 'Xe 29B-556.02', battery: 12, status: 'OFFLINE' },
]

export const incidents = [
  {
    id: 'INC-501',
    type: 'MISSING_STUDENT',
    severity: 'CRITICAL',
    tour: 'TI-1802',
    time: '09:42 05/07/2026',
    location: 'Checkpoint 2 - Hoàng thành Thăng Long',
    status: 'ACKNOWLEDGED',
    reporter: 'Nguyễn Văn Long',
  },
  {
    id: 'INC-502',
    type: 'MEDICAL',
    severity: 'MEDIUM',
    tour: 'TI-1802',
    time: '10:05 05/07/2026',
    location: 'Khu vực nghỉ chân',
    status: 'RESOLVED',
    reporter: 'Trịnh Thu Hà',
  },
  {
    id: 'INC-498',
    type: 'BEHAVIORAL',
    severity: 'LOW',
    tour: 'TI-1803',
    time: '14:20 10/06/2026',
    location: 'Sảnh chính bảo tàng',
    status: 'RESOLVED',
    reporter: 'Bùi Quốc Việt',
  },
]

export const accounts = [
  { id: 'ACC-001', name: 'Trần Minh Hải', email: 'hai.tran@ventourkids.vn', role: 'SALES_STAFF', status: 'ACTIVE' },
  { id: 'ACC-002', name: 'Ngô Thu Trang', email: 'trang.ngo@ventourkids.vn', role: 'SALES_STAFF', status: 'ACTIVE' },
  { id: 'ACC-003', name: 'Lê Văn Sơn', email: 'son.le@ventourkids.vn', role: 'TOUR_OPERATOR', status: 'ACTIVE' },
  { id: 'ACC-004', name: 'Đặng Thị Hòa', email: 'hoa.dang@ventourkids.vn', role: 'TOUR_OPERATOR', status: 'ACTIVE' },
  { id: 'ACC-005', name: 'Phạm Quang Huy', email: 'huy.pham@ventourkids.vn', role: 'TOUR_MANAGER', status: 'ACTIVE' },
  { id: 'ACC-006', name: 'Vũ Kim Ngân', email: 'ngan.vu@school.edu.vn', role: 'SCHOOL_REP', status: 'ACTIVE' },
  { id: 'ACC-007', name: 'Hoàng Bảo Châu', email: 'chau.hoang@ventourkids.vn', role: 'SALES_STAFF', status: 'SUSPENDED' },
]

export const auditLogs = [
  { id: 'LOG-9081', actor: 'Trần Minh Hải', action: 'UPDATE', entity: 'BookingRequest #BK-2601', time: '01/07/2026 09:12' },
  { id: 'LOG-9080', actor: 'Phạm Quang Huy', action: 'APPROVE', entity: 'Contract #CTR-330', time: '30/06/2026 16:40' },
  { id: 'LOG-9079', actor: 'Đặng Thị Hòa', action: 'CREATE', entity: 'OperationPlan #OP-118', time: '30/06/2026 11:02' },
  { id: 'LOG-9078', actor: 'Admin System', action: 'LOGIN', entity: 'Session', time: '30/06/2026 08:15' },
]

export const mediaQueue = [
  {
    id: 'MED-771',
    tour: 'TI-1802',
    uploader: 'Trịnh Thu Hà (Teacher)',
    type: 'photo',
    time: '09:30 05/07/2026',
    status: 'PENDING_REVIEW',
    thumb: 'https://images.unsplash.com/photo-1503919545889-aef636e10ad4?auto=format&fit=crop&w=600&q=80',
  },
  {
    id: 'MED-770',
    tour: 'TI-1802',
    uploader: 'Nguyễn Văn Long (Guide)',
    type: 'video',
    time: '09:12 05/07/2026',
    status: 'APPROVED',
    thumb: 'https://images.unsplash.com/photo-1472162072942-cd5147eb3902?auto=format&fit=crop&w=600&q=80',
  },
  {
    id: 'MED-769',
    tour: 'TI-1802',
    uploader: 'Phụ huynh Vũ Anh Dũng',
    type: 'photo',
    time: '08:58 05/07/2026',
    status: 'REJECTED',
    thumb: 'https://images.unsplash.com/photo-1490750967868-88aa4486c946?auto=format&fit=crop&w=600&q=80',
  },
]

export const news = [
  {
    id: 'NW-01',
    title: 'VentourKids ra mắt hệ thống điểm danh bằng khuôn mặt',
    date: '20/06/2026',
    excerpt: 'Công nghệ nhận diện khuôn mặt giúp giáo viên và hướng dẫn viên điểm danh nhanh và chính xác hơn tại mỗi checkpoint.',
    image: 'https://images.unsplash.com/photo-1522202176988-66273c2fd55f?auto=format&fit=crop&w=1000&q=80',
  },
  {
    id: 'NW-02',
    title: 'Chính sách bảo mật dữ liệu học sinh cập nhật tháng 6/2026',
    date: '05/06/2026',
    excerpt: 'Cập nhật quy định lưu trữ và xóa dữ liệu vị trí, hình ảnh theo yêu cầu phụ huynh.',
    image: 'https://images.unsplash.com/photo-1509062522246-3755977927d7?auto=format&fit=crop&w=1000&q=80',
  },
  {
    id: 'NW-03',
    title: 'Mùa hè 2026: hơn 12.000 học sinh đã tham gia tour cùng VentourKids',
    date: '28/05/2026',
    excerpt: 'Tổng kết mùa cao điểm với tỷ lệ hài lòng của phụ huynh đạt 97%.',
    image: 'https://images.unsplash.com/photo-1503676260728-1c00da094a0b?auto=format&fit=crop&w=1000&q=80',
  },
]
