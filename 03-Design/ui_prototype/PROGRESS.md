# VentourKids UI Prototype — Progress Log

Đọc file này trước khi tiếp tục làm việc trên `ui_prototype`. Ghi lại ai đã làm gì, quy ước đang dùng,
và phần còn thiếu — để session sau hoặc agent khác không phải dò lại từ đầu.

## Bối cảnh / Nguồn thiết kế

Prototype hi-fi bằng React + Tailwind cho toàn bộ màn hình web của VentourKids (KTBMS), dựa trên:

- `../SKILL.md` — hướng dẫn thiết kế chung (frontend-design skill).
- `../DESIGN.md` — design system bắt buộc tuân theo (màu, type scale, radius, layout pattern cho
  marketing/auth/dashboard). Đọc lại file này trước khi thêm màn hình mới.
- `../screenflows/screenflow_*.md` — nguồn xác thực duy nhất cho danh sách màn hình, ID (vd `SCH-04`),
  luồng điều hướng, và business rules (BR-xx) áp dụng cho từng màn hình.
- `../screenflows/README.md` — tổng số màn hình theo actor (bảng đối chiếu).

## Phạm vi đã chốt với người dùng

Người dùng đã chọn (qua AskUserQuestion) — **KHÔNG tự ý đổi phạm vi này nếu chưa hỏi lại**:

1. Chỉ làm nhóm **Web** (6 actor), **bỏ qua 4 actor Mobile** (Tour Guide, Teacher, Parent, Observer —
   tổng 54 màn hình, vốn thiết kế cho Flutter).
2. Có **điều hướng qua React Router** đúng theo screen flow (sidebar cho các màn hình cấp 1, các màn
   hình chi tiết/luồng con thì bấm xuyên qua từ danh sách/chi tiết, không hiện hết trong sidebar).
3. (Câu hỏi về mobile frame bị bỏ qua vì đã chọn chỉ-làm-web, không áp dụng.)

## Đã hoàn thành: 83/83 màn hình web

| Actor | Số màn hình | Route gốc | Trạng thái |
|---|---:|---|---|
| Guest (Public) | 10 | `/guest` | Xong — tự tay viết, làm mẫu tham chiếu cho phong cách marketing |
| Sales Staff | 11 | `/sales` | Xong — tự tay viết, làm mẫu tham chiếu cho phong cách dashboard |
| School Representative | 16 | `/school-rep` | Xong (qua subagent + tự hoàn thiện routes file) |
| Tour Manager | 16 | `/tour-manager` | Xong (qua subagent, thiếu 2 màn hình TM-15/TM-16 đã tự bổ sung) |
| Tour Operator Staff | 20 | `/tour-operator` | Xong (qua subagent, thiếu 8 màn hình OPS-13→20 đã tự bổ sung) |
| Admin | 10 | `/admin` | Xong (qua subagent, thiếu 8 màn hình ADM-03→10 đã tự bổ sung) |

`npx tsc --noEmit -p tsconfig.json` sạch lỗi và `npx vite build` chạy thành công tại thời điểm ghi log
này. `npm audit` báo **0 vulnerabilities** (đã nâng `vite` từ 5.4.21 → 6.4.3 để vá GHSA-67mh-4wv8-2f99,
GHSA-4w7w-66w2-5vf9, GHSA-v6wh-96g9-6wx3, GHSA-fx2h-pf6j-xcff — xem lịch sử chat để biết chi tiết).

## Ghi chú quan trọng về quá trình build 4 role dashboard cuối

4 role School Representative / Tour Manager / Tour Operator / Admin được giao cho **4 subagent chạy
song song**. Cả 4 đều **hết session quota giữa chừng** (lỗi "You've hit your session limit") trước khi
kịp báo cáo hoàn tất. Kết quả thực tế trên đĩa:

- School Representative: đủ 16/16 trang, chỉ thiếu file routes (`SchoolRepRoutes.tsx`) — đã tự viết.
- Tour Manager: 14/16 trang, thiếu `OperationReport.tsx` (TM-15) và `NotificationCenter.tsx` (TM-16) —
  đã tự viết dựa trên `data.ts` rất đầy đủ mà subagent đã kịp tạo (`operationReports`, `notifications`).
- Tour Operator: 12/20 trang, thiếu `LockPlan` (OPS-13), `TourLiveDashboard` (OPS-14),
  `MediaReviewQueue` (OPS-15), `OperationReportDraft` (OPS-16), `GenerateReport` (OPS-17),
  `TourPackageManagement` (OPS-18), `TrackerDeviceRegistry` (OPS-19), `RegisterTracker` (OPS-20) —
  đã tự viết cả 8, dùng data có sẵn (`checkpointAttendance`, `liveAlerts`, `trackerSummary`,
  `checklistResults`).
- Admin: chỉ 2/10 trang (Dashboard, AccountManagement), thiếu `AccountDetail` (ADM-03),
  `RoleAndPermission` (ADM-04), `RoleDetail` (ADM-05), `AuditLogs` (ADM-06), `SystemPolicies` (ADM-07),
  `DataRetentionPolicies` (ADM-08), `ErasureRequests` (ADM-09), `NotificationPolicies` (ADM-10) — đã tự
  viết cả 8, dùng `data.ts` rất đầy đủ mà subagent đã tạo (`roles`, `rolePermissions`, `allAuditLogs`,
  `erasureRequests`, `notificationPolicies`, `retentionCategories`).

**Hệ quả:** các trang do tôi tự viết để bù (14 trang ở Tour Manager/Tour Operator/Admin) được viết
nhanh, theo đúng cấu trúc/API component sẵn có, nhưng **chưa được ai review lại bằng mắt** trên trình
duyệt — chỉ mới qua `tsc` + `vite build` + curl smoke-test (200 OK), không có chụp ảnh màn hình thực tế
vì môi trường này không có `chromium-cli`/trình duyệt headless khả dụng. Nên xem đây là ưu tiên #1 nếu
tiếp tục.

## Kiến trúc / quy ước bắt buộc tuân theo khi thêm màn hình

Xem `src/routes/sales/` làm ví dụ mẫu đầy đủ nhất (11 màn hình, tự tay viết, không bị gián đoạn).

Mỗi role là 1 thư mục `src/routes/<role-kebab-case>/` gồm:

```text
nav.ts              // navGroups: { title?, items: NavItem[] }[] — chỉ liệt kê màn hình cấp 1 cho sidebar
screens.ts           // <role>Screens: ScreenEntry[] — liệt kê TẤT CẢ màn hình (id, label, path cụ thể)
data.ts              // (tuỳ chọn) re-export mock data dùng chung + thêm dữ liệu riêng cho role
pages/*.tsx          // 1 file / 1 màn hình, luôn bọc trong <DashboardLayout roleLabel=... roleSubLabel=... navGroups={navGroups}>
<Role>Routes.tsx      // default export, 1 <Routes> lồng nhau, path tương đối (không có tiền tố /role)
```

Sau đó mount vào `src/App.tsx`: `<Route path="/<role>/*" element={<RoleRoutes />} />`.

Component dùng chung ở `src/shared/components/`: `DashboardLayout`, `PublicHeader`/`PublicFooter`
(cho Guest), `AuthShell` (cho Login/Register/Forgot password), `PageHeader`, `Card`, `StatCard`,
`DataTable`, `StatusPill`, `EmptyState`, `Tabs`, `FilterBar`, `Button`, `BrandLogo`, `SectionLabel`.
Đọc code các component này trước khi tạo component mới — **không tạo trùng**.

Mock data dùng chung ở `src/shared/data/mockData.ts` (schools, bookings, tourPackages, tourInstances,
students, vehicles, guides, trackers, incidents, accounts, auditLogs, mediaQueue, news). Không sửa file
này khi có nhiều agent chạy song song — nếu cần thêm dữ liệu riêng cho 1 role, tạo file
`src/routes/<role>/data.ts` rồi re-export + bổ sung (xem `tour-manager/data.ts` hoặc `admin/data.ts`
làm ví dụ rất đầy đủ).

## Việc CHƯA làm (theo thứ tự ưu tiên đề xuất)

1. **QA bằng mắt cho 14 trang tự viết bù** (liệt kê ở mục trên) — mở `npm run dev`, đi qua từng route
   trong `screens.ts` của Tour Manager/Tour Operator/Admin, đối chiếu với `DESIGN.md` (đặc biệt: không
   lồng card trong card, radius/màu đúng token, không tràn ngang).
2. **4 actor Mobile chưa làm**: Tour Guide (14), Teacher (14), Parent (19), Observer (7) — tổng 54 màn
   hình. Người dùng đã chủ động hoãn phần này, cần hỏi lại xem có làm tiếp không, và nếu làm thì hỏi lại
   câu hỏi "mobile frame trong web hay responsive full-width" (lần trước người dùng chọn responsive
   full-width nhưng không áp dụng vì bỏ qua mobile).
3. Không có ảnh chụp màn hình tự động nào được tạo trong suốt quá trình — nếu có `chromium-cli` hoặc
   trình duyệt headless ở session sau, nên chụp ít nhất 1 màn hình đại diện mỗi role để review nhanh.
4. Prototype hoàn toàn tĩnh: form không submit thật, không có state toàn cục, không có auth thật —
   đúng như mục tiêu ban đầu (chỉ để xem giao diện), không cần làm thêm trừ khi người dùng yêu cầu.
5. Chưa viết test nào (không được yêu cầu).
6. `HomeGallery.tsx` (trang `/`) đang hard-code số lượng màn hình mỗi role trong mảng `ROLES` — nếu
   thêm/bớt màn hình, nhớ cập nhật số đếm ở đây cho khớp.

## Cách chạy

```bash
cd 03-Design/ui_prototype
npm install
npm run dev       # http://localhost:5173
npm run build     # kiểm tra tsc --noCheck + vite build
```
