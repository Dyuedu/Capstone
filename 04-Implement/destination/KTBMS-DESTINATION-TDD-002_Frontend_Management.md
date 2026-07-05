# KTBMS-DESTINATION-TDD-002 — Frontend Test Cases (Management UI)

| Field | Value |
| --------------- | ---------------------------------------- |
| **Document ID** | `KTBMS-DESTINATION-TDD-002` |
| **Parent** | `KTBMS-DESTINATION-TDD-000_Overview.md` |
| **Applies to** | `05-Development/ventourkid-web` |

---

## 1. Component Unit Tests (React Testing Library)

### DST-FE-001 — `DestinationListPage` ẩn nút "Thêm đối tác" khi thiếu `DESTINATION_MANAGE`

**Severity:** `HIGH`
**Feature Under Test:** `features/destination/pages/DestinationListPage.jsx`
**Test File:** `src/features/destination/pages/DestinationListPage.test.jsx`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-011`
**Oracle Source:** `KTBMS-DESTINATION-EDS-002 §4.1`

```jsx
test('ẩn nút "Thêm đối tác" khi user chỉ có DESTINATION_VIEW', () => {
  renderWithAuthUser({ permissions: ['DESTINATION_VIEW'] }, <DestinationListPage />);
  expect(screen.queryByRole('link', { name: /thêm đối tác/i })).not.toBeInTheDocument();
});

test('hiện nút "Thêm đối tác" khi user có DESTINATION_MANAGE', () => {
  renderWithAuthUser({ permissions: ['DESTINATION_VIEW', 'DESTINATION_MANAGE'] }, <DestinationListPage />);
  expect(screen.getByRole('link', { name: /thêm đối tác/i })).toBeInTheDocument();
});
```

**Expected Result (FAIL — dấu hiệu lỗi):** Nút vẫn hiện dù thiếu quyền `DESTINATION_MANAGE` — điều hướng tới `/management/destinations/new` sẽ bị `AccessRoute` chặn lại (redirect `/dashboard`), gây trải nghiệm click-rồi-bị-đá-ra khó hiểu cho user.

**Current Status:** 🔴 Not written

---

### DST-FE-002 — `DestinationDetailPage` disable toàn bộ input khi chỉ có `DESTINATION_VIEW`

**Severity:** `HIGH`
**Feature Under Test:** `features/destination/pages/DestinationDetailPage.jsx`
**Test File:** `DestinationDetailPage.test.jsx`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-012`
**Oracle Source:** `KTBMS-DESTINATION-EDS-002 §4.2`

```jsx
test('input readonly và ẩn nút Lưu/Kích hoạt khi chỉ có DESTINATION_VIEW', () => {
  renderWithAuthUser(
    { permissions: ['DESTINATION_VIEW'] },
    <DestinationDetailPage />,
    { route: '/management/destinations/dest-001' },
  );
  expect(screen.getByLabelText(/tên đối tác/i)).toBeDisabled();
  expect(screen.queryByRole('button', { name: /lưu thay đổi/i })).not.toBeInTheDocument();
  expect(screen.queryByRole('button', { name: /ngừng hợp tác/i })).not.toBeInTheDocument();
});
```

**Expected Result (FAIL):** Input vẫn editable hoặc nút Lưu vẫn hiện — user có thể submit form nhưng bị BE trả 403, gây lỗi UX (mất dữ liệu đã nhập).

**Current Status:** 🔴 Not written

---

### DST-FE-003 — `DestinationDetailPage` chuyển trạng thái qua 2 nút rời, không qua dropdown tự do

**Severity:** `MEDIUM`
**Feature Under Test:** `features/destination/pages/DestinationDetailPage.jsx`
**Test File:** `DestinationDetailPage.test.jsx`
**TDD Phase:** 🔴 RED
**Oracle Source:** `KTBMS-DESTINATION-EDS-002 §4.2 Gaps vs Prototype (G3)`

```jsx
test('không có <select> tự do cho status — chỉ có nút Kích hoạt/Ngừng hợp tác', () => {
  renderWithAuthUser(
    { permissions: ['DESTINATION_VIEW', 'DESTINATION_MANAGE'] },
    <DestinationDetailPage />,
    { route: '/management/destinations/dest-001' },
  );
  expect(screen.queryByLabelText(/trạng thái/i, { selector: 'select' })).not.toBeInTheDocument();
  expect(screen.getByRole('button', { name: /ngừng hợp tác/i })).toBeInTheDocument();
});
```

**Expected Result (FAIL):** Có `<select>` cho phép chọn tự do trạng thái (copy nguyên UI prototype mà không áp dụng Gap G3) — cho phép FE gửi `status` tuỳ ý qua `update()`, không khớp thiết kế backend tách `activate()`/`deactivate()` riêng (EDS-001 §11.3).

**Current Status:** 🔴 Not written

---

## 2. Frontend Integration Tests (MSW + RTL)

### DST-FE-INT-001 — Deactivate thành công → status pill cập nhật không cần reload

**Severity:** `HIGH`
**Feature Under Test:** `DestinationDetailPage` + `features/destination/api/destinationApi.js`
**Test File:** `src/features/destination/pages/DestinationDetailPage.integration.test.jsx`
**TDD Phase:** 🔴 RED

```jsx
test('click "Ngừng hợp tác" → gọi PATCH /destinations/:id/deactivate → pill đổi INACTIVE', async () => {
  server.use(
    rest.patch('/api/v1/destinations/:id/deactivate', (req, res, ctx) =>
      res(ctx.json({ success: true, data: { id: req.params.id, status: 'INACTIVE' } })),
    ),
  );
  renderWithAuthUser({ permissions: ['DESTINATION_VIEW', 'DESTINATION_MANAGE'] }, <DestinationDetailPage />, {
    route: '/management/destinations/dest-001',
  });

  await userEvent.click(screen.getByRole('button', { name: /ngừng hợp tác/i }));

  expect(await screen.findByText(/inactive/i)).toBeInTheDocument();
});
```

**Expected Result (FAIL):** Pill không cập nhật (cần F5 mới thấy) — state local không sync với response API.

**Current Status:** 🔴 Not written

---

### DST-FE-INT-002 — Submit thiếu `name` → hiển thị lỗi field từ `DST_VALIDATION_FAILED`

**Severity:** `MEDIUM`
**Feature Under Test:** `DestinationDetailPage` (create mode)
**Test File:** `DestinationDetailPage.integration.test.jsx`
**TDD Phase:** 🔴 RED

```jsx
test('backend trả DST_VALIDATION_FAILED → hiện lỗi đúng field, không điều hướng', async () => {
  server.use(
    rest.post('/api/v1/destinations', (req, res, ctx) =>
      res(ctx.status(200), ctx.json({
        success: false, code: 'DST_VALIDATION_FAILED', status: 400,
        details: [{ field: 'name', message: 'name is required' }],
      })),
    ),
  );
  renderWithAuthUser({ permissions: ['DESTINATION_MANAGE'] }, <DestinationDetailPage />, {
    route: '/management/destinations/new',
  });

  await userEvent.click(screen.getByRole('button', { name: /lưu đối tác/i }));

  expect(await screen.findByText(/name is required/i)).toBeInTheDocument();
  expect(mockNavigate).not.toHaveBeenCalled();
});
```

**Expected Result (FAIL):** Lỗi không hiển thị đúng field (chỉ toast generic), hoặc vẫn điều hướng về list dù request thất bại.

**Current Status:** 🔴 Not written

---

## 3. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN (commit) |
|-------|-----------|-----------------|-------------------|
| `DST-FE-001` | `DestinationListPage.test.jsx` | `[ ]` | — |
| `DST-FE-002` | `DestinationDetailPage.test.jsx` | `[ ]` | — |
| `DST-FE-003` | `DestinationDetailPage.test.jsx` | `[ ]` | — |
| `DST-FE-INT-001` | `DestinationDetailPage.integration.test.jsx` | `[ ]` | — |
| `DST-FE-INT-002` | `DestinationDetailPage.integration.test.jsx` | `[ ]` | — |

### 5.1 Red Gate Protocol

Stub Red Phase: `DestinationListPage`/`DestinationDetailPage` render `<div>Not implemented</div>` không có nút/input nào — mọi `getByRole`/`getByLabelText` trong test PHẢI FAIL (not found) trước khi implement UI thật.

---

## 4. Entry / Exit Criteria (bổ sung riêng cho Frontend)

- [ ] `PERMISSIONS.DESTINATION_VIEW`/`DESTINATION_MANAGE` đã được thêm vào `accessControl.js` trước khi viết test (nếu chưa, test import sẽ fail ở bước resolve module, không phải ở assertion — cần phân biệt 2 loại fail này khi review Red Gate)
- [ ] `npm test -- features/destination` toàn bộ xanh
- [ ] Không có `roles=` prop trên `<AccessRoute>` bọc route `/management/destinations*` (grep xác nhận — khớp ADR-05, khác pattern `salesOnly`/`tourManagerOnly` của Booking)

---

*TDD-002 Frontend (Management) v1.0 — Destination Partner Management, tạo 2026-07-02.*
