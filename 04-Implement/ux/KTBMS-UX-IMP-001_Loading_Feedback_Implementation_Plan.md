# KTBMS-UX-IMP-001 — Kế hoạch triển khai Loading / Busy feedback

| Field | Value |
| ----- | ----- |
| Document ID | `KTBMS-UX-IMP-001` |
| Scope | Web (Ops / Booking / Resource) + Mobile (Guide / Parent) |
| Goal | Mọi thao tác **Thêm / Gán / Lưu / Submit / Khoá** khi gọi API đều có feedback loading rõ, chặn double-submit |
| Status | **Implemented** (2026-08-02) |
| Related | Op-plan Vehicles/Guides/Students/Checkpoints, Booking create flows, Guide itinerary, Parent dashboard |
| Shared UI | Web: `ventourkid-web/src/shared/components/ui/InlineSpinner.jsx` · Mobile: `CircularProgressIndicator` |

---

## 1. Intent

Hiện nhiều màn chỉ `disabled` nút hoặc đổi text trong `<option>`, người dùng không thấy hệ thống đang xử lý → dễ bấm lại, cảm giác “treo”.

Kế hoạch này chuẩn hoá **bộ hiệu ứng loading** và checklist triển khai theo ưu tiên P0 → P2.

---

## 2. Bộ hiệu ứng chuẩn (dùng lại, không invent mới)

| Code | Tên | Khi nào dùng | Cách làm |
| ---- | --- | ------------ | -------- |
| **A** | Button spinner | Add / Save / Submit / Khoá / START–COMPLETE | `InlineSpinner` + chữ `Đang…` trên nút + `disabled` |
| **B** | Field / select busy | Gán xe, tracker, HDV, xếp lớp | Spinner cạnh label + placeholder option `Đang gán…` + disable control |
| **C** | List / page loading | Lần đầu tải danh sách / workspace | Block “Đang tải…” hoặc skeleton rows (không để màn trắng) |
| **D** | Search debounce spinner | Tìm HDV / HS / resource trong dropdown | Spinner nhỏ trong panel kết quả khi `searching` |
| **E** | Row action spinner | Gỡ / xoá / cập nhật 1 dòng | Chỉ dòng đó hiện `Đang gỡ…` / spinner; các dòng khác vẫn dùng được |
| **F** | Overlay / progress | Import Excel, upload file lớn, lock READY lâu | Overlay nhẹ + text tiến trình; chặn đóng modal giữa chừng nếu unsafe |
| **G** | Optimistic disable | Mọi pending call | Luôn kèm A/B/E — không chỉ disable im lặng |

**Quy tắc cứng**

1. Nút **Thêm / Gán / Lưu / Khoá / Submit** khi gọi API → bắt buộc **A** (hoặc **B** nếu control là select).
2. Không chỉ đổi text trong `<option>` mà không có spinner.
3. Lỗi API → revert control (nếu select) + toast; tắt loading trong `finally`.
4. Không dùng full-page spinner cho thao tác 1 field nhỏ.

---

## 3. Checklist triển khai

### Phase P0 — Add / Submit dễ double-click (làm trước)

| ID | Màn / hành động | File chính (ước lượng) | Hiệu ứng | Done |
| -- | --------------- | ---------------------- | -------- | ---- |
| P0-1 | Tab Xe — **Thêm dòng xe** | `VehiclesTab.jsx` | **A** `Đang thêm…` | ☑ |
| P0-2 | Tab HDV — **Thêm HDV** (mới / từ search) | `GuideAssignmentTab.jsx` | **A** + **D** khi search | ☑ |
| P0-3 | Ready — **Khoá & sẵn sàng** | `ReadyCheckTab.jsx` / workspace | **A** + **F** nếu >2s | ☑ |
| P0-4 | Workspace — **START** / **COMPLETE** | `OperationPlanWorkspacePage.jsx` | **A** | ☑ |
| P0-5 | Tạo booking / proposal / offline booking | `CreateBookingRequestPage.jsx`, `CreateProposalPage.jsx`, `CreateOfflineBookingPage.jsx` | **A** trên Submit | ☑ |

### Phase P1 — Gán resource (Ops dùng hàng ngày)

| ID | Màn / hành động | File chính | Hiệu ứng | Done |
| -- | --------------- | ---------- | -------- | ---- |
| P1-1 | Tab Xe — **Gán xe thật** (registry) | `VehiclesTab.jsx` | **B** (đã có text; bổ sung spinner) | ☑ |
| P1-2 | Tab Xe — **Xếp HDV lên xe** | `VehiclesTab.jsx` | **B** | ☑ |
| P1-3 | Tab HDV — **Xếp xe** (VehiclePicker) | `GuideAssignmentTab.jsx` | **B** khi đổi xe | ☑ |
| P1-4 | Tab HS — **Xếp xe** từng HS | `StudentsTab.jsx` | **B** (đã có text; bổ sung spinner nếu thiếu) | ☑ |
| P1-5 | Tab HS — **Tự động xếp theo lớp** | `StudentsTab.jsx` | **A** trên nút | ☑ |
| P1-6 | Tab Checkpoint — **Thêm / lưu plan-item** | `CheckpointsTab.jsx` | **A** | ☑ |
| P1-7 | Tab Xe — **Gán tracker** | `VehiclesTab.jsx` | **B** — *đã có, giữ chuẩn* | ☑ |

### Phase P2 — Import / upload / Mobile

| ID | Màn / hành động | File chính | Hiệu ứng | Done |
| -- | --------------- | ---------- | -------- | ---- |
| P2-1 | Import roster Excel | `RosterImportModal` | **F** (LinearProgress + block close khi uploading) | ☑ |
| P2-2 | Upload hợp đồng / bảo hiểm | `InsuranceTab.jsx` | **F** / spinner upload + verify | ☑ |
| P2-3 | Đăng ký tracker / xe mới (Resource) | `TrackerDetailPage.jsx`, `VehicleDetailPage.jsx` | **A** | ☑ |
| P2-4 | Đổi status tracker | `TrackerDetailPage.jsx` | **A** | ☑ |
| P2-5 | Guide — start điểm danh / livestream | itinerary + offline attendance + live setup | **A** | ☑ |
| P2-6 | Guide — hoàn thành checkpoint | `guide_itinerary_page.dart` | **A** | ☑ |
| P2-7 | Parent dashboard lần tải | parent dashboard page/viewmodel | **C** full-page; empty → “Chưa có dữ liệu” | ☑ |
| P2-8 | Offline attendance sync | `offline_attendance_page.dart` | **A** + SnackBar kết quả | ☑ |

---

## 4. Pattern code (Web)

### 4.1 Button (A)

```jsx
<Button size="sm" onClick={handleCreate} disabled={!canSubmit || creating}>
  {creating ? (
    <>
      <InlineSpinner size={12} className="border-t-white" />
      Đang thêm…
    </>
  ) : (
    'Thêm'
  )}
</Button>
```

### 4.2 Select / gán (B)

```jsx
<label className="…">
  <span className="flex items-center gap-1.5">
    Tracker
    {(assigning || loadingList) ? <InlineSpinner size={12} /> : null}
  </span>
  <select disabled={!canEdit || assigning || loadingList} onChange={handleAssign} …>
    <option value="">
      {loadingList ? 'Đang tải…' : assigning ? 'Đang gán…' : '— Chưa gán —'}
    </option>
    …
  </select>
</label>
```

### 4.3 Search (D)

- Debounce ≥ 250–300ms.
- Khi `searching`: hiện `InlineSpinner` + “Đang tìm…” trong panel.
- Khi xong: list hoặc empty state; không giữ spinner.

### 4.4 Row action (E)

- State theo id: `unassigningId === row.id`.
- Chỉ disable nút của row đó.

---

## 5. Pattern code (Mobile)

- Button pending: `CircularProgressIndicator(strokeWidth: 2)` trong `FilledButton` / `Icon` slot + disable `onPressed`.
- Page load: `Center(child: CircularProgressIndicator())` hoặc skeleton list.
- Không block cả app bằng dialog loading trừ khi thao tác > ~3s và không có chỗ gắn spinner.

---

## 6. Definition of Done (mỗi item checklist)

- [x] Có state `*ing` / `*ingId` và `finally` luôn clear.
- [x] UI hiện spinner hoặc chữ `Đang…` (không chỉ `disabled`).
- [x] Double-click không tạo 2 request (disabled khi pending).
- [x] Lỗi: toast + control revert nếu cần.
- [x] Không regression: tracker `IN_USE` vẫn disabled + label “đang sử dụng”.

---

## 7. Thứ tự sprint gợi ý

| Sprint | Nội dung | Estimate (rough) | Status |
| ------ | -------- | ---------------- | ------ |
| S1 | P0-1 … P0-5 | 0.5–1 ngày | Done |
| S2 | P1-1 … P1-6 | 1 ngày | Done |
| S3 | P2-1 … P2-4 (web import/upload/resource) | 0.5–1 ngày | Done |
| S4 | P2-5 … P2-8 (mobile) | 0.5–1 ngày | Done |

Sau mỗi sprint: smoke test Op-plan (thêm xe → gán tracker → thêm HDV → khoá READY) + 1 flow booking create.

---

## 8. Out of scope

- Đổi design system / thêm thư viện skeleton mới (trừ khi team chốt sau).
- Loading cho SSE/tracking realtime map (đã có channel riêng).
- Backend API thay đổi — chỉ UX client.

---

## 9. Tracking

Cập nhật cột **Done** trong §3 khi merge từng item. Baseline + triển khai 2026-08-02:

- Tab Xe — gán tracker (**B**)
- Guide itinerary — hoàn thành checkpoint (**A**)
- Toàn bộ P0–P2 đã đánh ☑
