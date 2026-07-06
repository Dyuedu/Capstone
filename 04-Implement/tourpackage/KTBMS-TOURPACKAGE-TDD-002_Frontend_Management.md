# KTBMS-TOURPACKAGE-TDD-002 — Frontend Test Cases (Management UI)

| Field | Value |
| --------------- | ---------------------------------------- |
| **Document ID** | `KTBMS-TOURPACKAGE-TDD-002` |
| **Parent** | `KTBMS-TOURPACKAGE-TDD-000_Overview.md` |
| **Applies to** | `05-Development/ventourkid-web` |

---

## 1. Component Unit Tests (React Testing Library)

### PKG-FE-MGT-001 — Publish có cảnh báo mềm nếu thiếu `durationDays`/`basePrice`, không chặn submit

**Severity:** `MEDIUM`
**Feature Under Test:** `features/tourpackage/pages/TourPackageDetailPage.jsx`
**Test File:** `TourPackageDetailPage.test.jsx`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-012`
**Oracle Source:** `KTBMS-TOURPACKAGE-EDS-002 §4.2`

```jsx
test('publish khi thiếu durationDays/basePrice → hiện confirm dialog, KHÔNG chặn nếu user xác nhận', async () => {
  server.use(
    rest.get('/api/v1/tour-packages/pkg-001', (req, res, ctx) =>
      res(ctx.json({ success: true, data: { id: 'pkg-001', status: 'DRAFT', durationDays: null, basePrice: null } })),
    ),
    rest.patch('/api/v1/tour-packages/pkg-001/publish', (req, res, ctx) =>
      res(ctx.json({ success: true, data: { id: 'pkg-001', status: 'PUBLISHED' } })),
    ),
  );
  renderWithAuthUser({ permissions: ['TOURPACKAGE_VIEW', 'TOURPACKAGE_MANAGE'] }, <TourPackageDetailPage />, {
    route: '/management/tour-packages/pkg-001',
  });

  await userEvent.click(await screen.findByRole('button', { name: /publish/i }));
  expect(screen.getByText(/chưa có thời lượng\/giá/i)).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: /vẫn publish/i }));

  expect(await screen.findByText(/published/i)).toBeInTheDocument();
});
```

**Expected Result (FAIL):** Nút publish bị disable hoàn toàn khi thiếu field (implement nhầm thành ràng buộc cứng — vi phạm ADR-09 §Consequences, xem TDD-001 `PKG-TC-002`).

**Current Status:** 🔴 Not written

---

### PKG-FE-MGT-002 — Nút hành động đổi đúng theo trạng thái hiện tại (state machine 4 giá trị)

**Severity:** `HIGH`
**Feature Under Test:** `TourPackageDetailPage.jsx`
**Test File:** `TourPackageDetailPage.test.jsx`
**TDD Phase:** 🔴 RED
**Oracle Source:** `KTBMS-TOURPACKAGE-EDS-002 §4.2` (bảng nút hành động theo trạng thái)

```jsx
test.each([
  ['DRAFT', ['Publish', 'Huỷ bản nháp']],
  ['PUBLISHED', ['Ngừng cung cấp', 'Lưu trữ']],
  ['DEACTIVATED', ['Kích hoạt lại', 'Lưu trữ']],
  ['ARCHIVED', []],
])('trạng thái %s hiện đúng nút hành động', async (status, expectedButtons) => {
  server.use(rest.get('/api/v1/tour-packages/pkg-001', (req, res, ctx) =>
    res(ctx.json({ success: true, data: { id: 'pkg-001', status } })),
  ));
  renderWithAuthUser({ permissions: ['TOURPACKAGE_VIEW', 'TOURPACKAGE_MANAGE'] }, <TourPackageDetailPage />, {
    route: '/management/tour-packages/pkg-001',
  });

  for (const label of expectedButtons) {
    expect(await screen.findByRole('button', { name: new RegExp(label, 'i') })).toBeInTheDocument();
  }
  if (status === 'ARCHIVED') {
    expect(screen.queryByRole('button', { name: /publish|ngừng|kích hoạt|lưu trữ/i })).not.toBeInTheDocument();
  }
});
```

**Expected Result (FAIL):** Hiện nút không hợp lệ theo trạng thái (vd nút "Publish" khi đã ARCHIVED) — user bấm sẽ nhận lỗi `PKG_INVALID_STATUS_TRANSITION` từ backend, trải nghiệm kém.

**Current Status:** 🔴 Not written

---

### PKG-FE-MGT-003 — Tab Lịch trình: dropdown Activity chỉ populate ACTIVE, báo lỗi đúng field khi backend trả `PKG_ACTIVITY_NOT_USABLE`

**Severity:** `HIGH`
**Feature Under Test:** `features/tourpackage/components/ItineraryItemForm.jsx`
**Test File:** `ItineraryItemForm.test.jsx`
**TDD Phase:** 🔴 RED
**Oracle Source:** `KTBMS-TOURPACKAGE-EDS-002 §4.2` Tab Lịch trình

```jsx
test('backend trả PKG_ACTIVITY_NOT_USABLE → lỗi hiện dưới dropdown activity', async () => {
  server.use(
    rest.post('/api/v1/tour-packages/pkg-001/itinerary-items', (req, res, ctx) =>
      res(ctx.status(200), ctx.json({ success: false, code: 'PKG_ACTIVITY_NOT_USABLE', status: 409 })),
    ),
  );
  renderWithAuthUser({ permissions: ['TOURPACKAGE_MANAGE'] }, <ItineraryItemForm tourPackageId="pkg-001" />);

  await userEvent.click(screen.getByRole('button', { name: /thêm điểm dừng/i }));

  expect(await screen.findByText(/not usable/i)).toBeInTheDocument();
  expect(screen.getByLabelText(/hoạt động/i)).toHaveAttribute('aria-invalid', 'true');
});
```

**Expected Result (FAIL):** Lỗi hiện toast chung, không gắn vào field — user không biết cần đổi activity nào.

**Current Status:** 🔴 Not written

---

## 2. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN (commit) |
|-------|-----------|-----------------|-------------------|
| `PKG-FE-MGT-001` | `TourPackageDetailPage.test.jsx` | `[ ]` | — |
| `PKG-FE-MGT-002` | `TourPackageDetailPage.test.jsx` | `[ ]` | — |
| `PKG-FE-MGT-003` | `ItineraryItemForm.test.jsx` | `[ ]` | — |

---

*TDD-002 Frontend (Management) v1.0 — Tour Package Management, tạo 2026-07-02.*
