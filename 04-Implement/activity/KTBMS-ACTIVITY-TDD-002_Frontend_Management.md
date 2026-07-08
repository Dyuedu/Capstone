# KTBMS-ACTIVITY-TDD-002 — Frontend Test Cases (Management UI)

| Field | Value |
| --------------- | ---------------------------------------- |
| **Document ID** | `KTBMS-ACTIVITY-TDD-002` |
| **Parent** | `KTBMS-ACTIVITY-TDD-000_Overview.md` |
| **Applies to** | `05-Development/ventourkid-web` |

---

## 1. Component Unit Tests (React Testing Library)

### ACT-FE-001 — `ActivityDetailPage` dropdown destination chỉ liệt kê ACTIVE (trừ khi edit activity có destination INACTIVE sẵn)

**Severity:** `HIGH`
**Feature Under Test:** `features/activity/pages/ActivityDetailPage.jsx`
**Test File:** `src/features/activity/pages/ActivityDetailPage.test.jsx`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-008`
**Oracle Source:** `KTBMS-ACTIVITY-EDS-002 §4.2`

```jsx
test('mode "new": dropdown destination chỉ hiện các destination ACTIVE', async () => {
  server.use(
    rest.get('/api/v1/destinations', (req, res, ctx) =>
      res(ctx.json({ success: true, data: [
        { id: 'd1', name: 'Bảo tàng A', status: 'ACTIVE' },
        { id: 'd2', name: 'Làng nghề B', status: 'INACTIVE' },
      ] })),
    ),
  );
  renderWithAuthUser({ permissions: ['ACTIVITY_MANAGE'] }, <ActivityDetailPage />, { route: '/management/activities/new' });

  await userEvent.click(screen.getByLabelText(/điểm đến/i));
  expect(screen.getByText('Bảo tàng A')).toBeInTheDocument();
  expect(screen.queryByText('Làng nghề B')).not.toBeInTheDocument();
});

test('mode "edit": vẫn hiện destination hiện tại dù đã INACTIVE, kèm cảnh báo', async () => {
  server.use(
    rest.get('/api/v1/activities/act-001', (req, res, ctx) =>
      res(ctx.json({ success: true, data: { id: 'act-001', destinationId: 'd2', destinationName: 'Làng nghề B' } })),
    ),
  );
  renderWithAuthUser({ permissions: ['ACTIVITY_VIEW', 'ACTIVITY_MANAGE'] }, <ActivityDetailPage />, { route: '/management/activities/act-001' });

  expect(await screen.findByText('Làng nghề B')).toBeInTheDocument();
  expect(screen.getByText(/hiện không hoạt động/i)).toBeInTheDocument();
});
```

**Expected Result (FAIL):** Destination INACTIVE bị lẫn vào dropdown ở mode "new" (user có thể chọn nhầm, dẫn tới lỗi 409 muộn); hoặc mode "edit" không hiện được destination hiện tại (mất dữ liệu hiển thị).

**Current Status:** 🔴 Not written

---

### ACT-FE-002 — Ẩn nút "Thêm hoạt động" khi thiếu `ACTIVITY_MANAGE`

**Severity:** `MEDIUM`
**Feature Under Test:** `features/activity/pages/ActivityListPage.jsx`
**Test File:** `ActivityListPage.test.jsx`
**TDD Phase:** 🔴 RED
**Oracle Source:** `KTBMS-ACTIVITY-EDS-002 §4.1`

```jsx
test('ẩn nút "Thêm hoạt động" khi chỉ có ACTIVITY_VIEW', () => {
  renderWithAuthUser({ permissions: ['ACTIVITY_VIEW'] }, <ActivityListPage />);
  expect(screen.queryByRole('link', { name: /thêm hoạt động/i })).not.toBeInTheDocument();
});
```

**Expected Result (FAIL):** Nút vẫn hiện dù thiếu quyền.

**Current Status:** 🔴 Not written

---

## 2. Frontend Integration Tests (MSW + RTL)

### ACT-FE-INT-001 — Submit với destination INACTIVE (do backend trả lỗi trễ, race condition) → hiện lỗi đúng field

**Severity:** `HIGH`
**Feature Under Test:** `ActivityDetailPage` submit flow
**Test File:** `ActivityDetailPage.integration.test.jsx`
**TDD Phase:** 🔴 RED

```jsx
test('backend trả ACT_DESTINATION_NOT_ACTIVE → lỗi hiện dưới dropdown destination, không phải toast chung', async () => {
  server.use(
    rest.post('/api/v1/activities', (req, res, ctx) =>
      res(ctx.status(200), ctx.json({
        success: false, code: 'ACT_DESTINATION_NOT_ACTIVE', status: 409,
        message: 'Destination must be ACTIVE to link a new activity',
      })),
    ),
  );
  renderWithAuthUser({ permissions: ['ACTIVITY_MANAGE'] }, <ActivityDetailPage />, { route: '/management/activities/new' });

  await userEvent.click(screen.getByRole('button', { name: /lưu hoạt động/i }));

  expect(await screen.findByText(/destination must be active/i)).toBeInTheDocument();
  // Lỗi PHẢI gắn vào field destinationId, không phải toast rời (khớp EDS-002 §4.2 Error handling)
  expect(screen.getByLabelText(/điểm đến/i)).toHaveAttribute('aria-invalid', 'true');
});
```

**Expected Result (FAIL):** Lỗi chỉ hiện toast chung chung "Có lỗi xảy ra", user không biết cần đổi lại destination nào.

**Current Status:** 🔴 Not written

---

## 3. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN (commit) |
|-------|-----------|-----------------|-------------------|
| `ACT-FE-001` | `ActivityDetailPage.test.jsx` | `[ ]` | — |
| `ACT-FE-002` | `ActivityListPage.test.jsx` | `[ ]` | — |
| `ACT-FE-INT-001` | `ActivityDetailPage.integration.test.jsx` | `[ ]` | — |

### 5.1 Red Gate Protocol

Stub Red Phase: `ActivityListPage`/`ActivityDetailPage` render `<div>Not implemented</div>` — mọi `getByRole`/`getByLabelText` PHẢI FAIL trước khi implement UI thật.

---

## 4. Entry / Exit Criteria (bổ sung riêng Frontend)

- [ ] `PERMISSIONS.ACTIVITY_VIEW`/`ACTIVITY_MANAGE` đã thêm vào `accessControl.js`
- [ ] `npm test -- features/activity` xanh
- [ ] Destination feature (`features/destination`) đã tồn tại — `ActivityDetailPage` gọi `GET /destinations` để populate dropdown, cần API đó hoạt động trước

---

*TDD-002 Frontend (Management) v1.0 — Activity Catalog Management, tạo 2026-07-02.*
