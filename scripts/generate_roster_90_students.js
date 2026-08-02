const fs = require('fs')
const path = require('path')

const output = path.resolve(__dirname, '../06-Testing/mock-data/roster_90_students_3_buses.csv')
const headers = ['TT', 'Họ và tên HS', 'Ngày sinh', 'Lớp', 'Mã định danh', 'Tên phụ huynh', 'SĐT phụ huynh', 'Lưu ý đặc biệt', 'Số xe', 'Loại Xe']
const familyNames = ['Nguyễn', 'Trần', 'Lê', 'Phạm', 'Hoàng', 'Vũ', 'Đặng', 'Bùi', 'Đỗ', 'Hồ']
const middleNames = ['Minh', 'Thảo', 'Gia', 'Thanh', 'Quang', 'Ngọc', 'Khánh', 'Bảo', 'Anh', 'Tuệ']
const givenNames = ['An', 'Bình', 'Chi', 'Dũng', 'Giang', 'Hà', 'Khang', 'Linh', 'Minh', 'Ngọc']
const rows = [headers]

for (let i = 1; i <= 90; i += 1) {
  const bus = Math.ceil(i / 30)
  const className = `5${String.fromCharCode(64 + Math.ceil(i / 15))}`
  const name = `${familyNames[(i - 1) % familyNames.length]} ${middleNames[(i + 2) % middleNames.length]} ${givenNames[(i + 5) % givenNames.length]}`
  const parent = `${familyNames[(i + 3) % familyNames.length]} ${middleNames[(i + 6) % middleNames.length]} ${givenNames[(i + 1) % givenNames.length]}`
  const date = `${String((i % 28) + 1).padStart(2, '0')}/${String((i % 12) + 1).padStart(2, '0')}/2015`
  rows.push([
    String(i), name, date, className, `2015${String(i).padStart(8, '0')}`, parent,
    `09${String(10000000 + i).slice(-8)}`, i % 17 === 0 ? 'Dị ứng thực phẩm nhẹ' : '',
    `Xe ${String(bus).padStart(2, '0')}`, 'Xe 45 chỗ',
  ])
}

const adults = [
  ['Lê Thị Hương', 'PH', '5A', '0908000001', 'Phụ huynh đi cùng xe 01', 'Xe 01'],
  ['Nguyễn Thị Mai', 'GVCN', '5A+5B', '0908000002', 'Giáo viên chủ nhiệm xe 01', 'Xe 01'],
  ['Trần Văn Long', 'GV', '5A+5B', '0908000003', 'Giáo viên đi cùng xe 01', 'Xe 01'],
  ['Phạm Thị Lan', 'PH', '5B', '0908000004', 'Phụ huynh đi cùng xe 02', 'Xe 02'],
  ['Vũ Thị Thu', 'GVCN', '5C+5D', '0908000005', 'Giáo viên chủ nhiệm xe 02', 'Xe 02'],
  ['Đặng Văn Sơn', 'GV', '5C+5D', '0908000006', 'Giáo viên đi cùng xe 02', 'Xe 02'],
  ['Bùi Thị Nga', 'PH', '5D', '0908000007', 'Phụ huynh đi cùng xe 03', 'Xe 03'],
  ['Đỗ Thị Vân', 'GVCN', '5E+5F', '0908000008', 'Giáo viên chủ nhiệm xe 03', 'Xe 03'],
  ['Hồ Văn Nam', 'GV', '5E+5F', '0908000009', 'Giáo viên đi cùng xe 03', 'Xe 03'],
]
adults.forEach(([name, role, className, phone, notes, bus], index) => rows.push([
  String(91 + index), name, role, className, '', '', phone, notes, bus, 'Xe 45 chỗ',
]))

const escapeCsv = (value) => `"${String(value).replaceAll('"', '""')}"`
fs.writeFileSync(output, `${rows.map((row) => row.map(escapeCsv).join(',')).join('\n')}\n`, 'utf8')
