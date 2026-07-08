# KTBMS-TOURPACKAGE-TDD-003 — Frontend Test Cases (Public UI)

| Field | Value |
| --------------- | ---------------------------------------- |
| **Document ID** | `KTBMS-TOURPACKAGE-TDD-003` |
| **Parent** | `KTBMS-TOURPACKAGE-TDD-000_Overview.md` |
| **Applies to** | `05-Development/ventourkid-web` |

---

## 1. Component Unit Tests (React Testing Library)

### PKG-FE-PUB-001 — `PublicTourPackageListPage` render được khi chưa từng đăng nhập (không có token trong storage)

**Severity:** `CRITICAL`
**Feature Under Test:** `features/tourpackage/pages/PublicTourPackageListPage.jsx`
**Test File:** `src/features/tourpackage/pages/PublicTourPackageListPage.test.jsx`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-011`
**Oracle Source:** `KTBMS-TOURPACKAGE-EDS-003 §1` (route công khai, BR-69)

```jsx
test('render thành công khi authStorage hoàn toàn rỗng (Guest chưa từng đăng nhập)', async () => {
  localStorage.clear(); // đảm bảo không có access token nào, khác mọi test page khác trong dự án luôn cần renderWithAuthUser
  server.use(
    rest.get('/api/v1/public/tour-packages', (req, res, ctx) => {
      // Assert quan trọng nhất: request KHÔNG được kèm header Authorization
      expect(req.headers.get('Authorization')).toBeNull();
      return res(ctx.json({ success: true, data: [] }));
    }),
  );

  render(<MemoryRouter initialEntries={['/tour-packages']}><PublicTourPackageListPage /></MemoryRouter>);

  expect(await screen.findByText(/gói tour/i)).toBeInTheDocument();
});
```

**Expected Result (FAIL):** Component throw lỗi vì cố đọc `authStorage`/`useAuthStore` bắt buộc phải có user (component code lỡ tái sử dụng logic từ trang nội bộ mà không tách riêng); hoặc request tự động đính kèm `Authorization` header rỗng/invalid do dùng chung `axiosClient` có interceptor — PHẢI dùng client riêng không có interceptor gắn token (xem EDS-003 §3.1).

**Current Status:** 🔴 Not written
**Implementation Note:** Đây là test khác biệt nhất trong toàn bộ 3 module catalog — MỌI page khác trong dự án đều test qua `renderWithAuthUser` (luôn có user), đây là page DUY NHẤT phải test được trạng thái "không có user" như 1 happy path, không phải edge case.

---

### PKG-FE-PUB-002 — Route `/tour-packages` KHÔNG nằm trong `ProtectedRoute`

**Severity:** `CRITICAL`
**Feature Under Test:** `app/router.jsx`
**Test File:** `src/app/router.test.jsx`
**TDD Phase:** 🔴 RED
**Oracle Source:** `KTBMS-TOURPACKAGE-EDS-003 §1`

```jsx
test('route /tour-packages KHÔNG redirect về /login khi chưa đăng nhập', async () => {
  localStorage.clear();
  render(<RouterProvider router={router} initialEntries={['/tour-packages']} />);

  await waitFor(() => {
    expect(screen.queryByText(/đăng nhập/i)).not.toBeInTheDocument();
  });
  expect(window.location.pathname).toBe('/tour-packages');
});
```

**Expected Result (FAIL):** Bị `ProtectedRoute` redirect sang `/login` — chứng tỏ route bị đặt nhầm vị trí trong `router.jsx` (vào children của `ProtectedRoute` thay vì `RootLayout`).

**Current Status:** 🔴 Not written

---

### PKG-FE-PUB-003 — CTA "Gửi yêu cầu đặt tour" điều hướng đúng theo trạng thái đăng nhập/role

**Severity:** `MEDIUM`
**Feature Under Test:** `features/tourpackage/pages/PublicTourPackageDetailPage.jsx`
**Test File:** `PublicTourPackageDetailPage.test.jsx`
**TDD Phase:** 🔴 RED
**Oracle Source:** `KTBMS-TOURPACKAGE-EDS-003 §3.2`

```jsx
test.each([
  [null, '/login?redirect=/tour-packages/pkg-001'],
  [{ role: 'SCHOOL_REPRESENTATIVE' }, '/school-rep/tours/pkg-001/book'],
])('user %s → CTA điều hướng %s', async (user, expectedPath) => {
  if (user) setAuthUser(user); else localStorage.clear();
  render(<MemoryRouter initialEntries={['/tour-packages/pkg-001']}><PublicTourPackageDetailPage /></MemoryRouter>);

  await userEvent.click(await screen.findByRole('button', { name: /gửi yêu cầu đặt tour/i }));
  expect(mockNavigate).toHaveBeenCalledWith(expectedPath);
});

test('user role khác SCHOOL_REPRESENTATIVE (vd TOUR_OPERATOR_STAFF) → ẩn CTA', async () => {
  setAuthUser({ role: 'TOUR_OPERATOR_STAFF' });
  render(<MemoryRouter initialEntries={['/tour-packages/pkg-001']}><PublicTourPackageDetailPage /></MemoryRouter>);

  expect(screen.queryByRole('button', { name: /gửi yêu cầu đặt tour/i })).not.toBeInTheDocument();
  expect(await screen.findByText(/chỉ đại diện nhà trường/i)).toBeInTheDocument();
});
```

**Expected Result (FAIL):** CTA điều hướng sai path, hoặc vẫn hiện cho role không phù hợp (dẫn tới lỗi 403 phía Booking sau khi click).

**Current Status:** 🔴 Not written

---

### PKG-FE-PUB-004 — Package không tồn tại / đang DRAFT → cùng 1 trang "Không tìm thấy" (không phân biệt)

**Severity:** `MEDIUM`
**Feature Under Test:** `PublicTourPackageDetailPage.jsx`
**Test File:** `PublicTourPackageDetailPage.test.jsx`
**TDD Phase:** 🔴 RED
**Oracle Source:** `KTBMS-TOURPACKAGE-EDS-003 §3.2`, `KTBMS-TOURPACKAGE-EDS-001 §9.3`

```jsx
test('API trả PKG_TOURPACKAGE_NOT_FOUND → hiện trang "Không tìm thấy" chung, không gợi ý lý do', async () => {
  server.use(rest.get('/api/v1/public/tour-packages/pkg-draft', (req, res, ctx) =>
    res(ctx.status(200), ctx.json({ success: false, code: 'PKG_TOURPACKAGE_NOT_FOUND', status: 404 })),
  ));
  render(<MemoryRouter initialEntries={['/tour-packages/pkg-draft']}><PublicTourPackageDetailPage /></MemoryRouter>);

  expect(await screen.findByText(/không tìm thấy gói tour/i)).toBeInTheDocument();
  expect(screen.queryByText(/chưa publish|draft|nháp/i)).not.toBeInTheDocument();
});
```

**Expected Result (FAIL):** Hiện thông báo tiết lộ "gói tour này tồn tại nhưng chưa publish" — lộ thông tin nội bộ cho Guest.

**Current Status:** 🔴 Not written

---

## 2. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN (commit) |
|-------|-----------|-----------------|-------------------|
| `PKG-FE-PUB-001` | `PublicTourPackageListPage.test.jsx` | `[ ]` | — |
| `PKG-FE-PUB-002` | `router.test.jsx` | `[ ]` | — |
| `PKG-FE-PUB-003` | `PublicTourPackageDetailPage.test.jsx` | `[ ]` | — |
| `PKG-FE-PUB-004` | `PublicTourPackageDetailPage.test.jsx` | `[ ]` | — |

### 5.1 Red Gate Protocol

Stub Red Phase: `PublicTourPackageListPage`/`PublicTourPackageDetailPage` render `<div>Not implemented</div>` — mọi assertion PHẢI FAIL trước khi implement thật.

---

## 3. Entry / Exit Criteria (bổ sung riêng Public UI)

- [ ] `npm test -- features/tourpackage/pages/Public` xanh
- [ ] **`PKG-FE-PUB-001` và `PKG-FE-PUB-002` PHẢI pass trước khi coi module hoàn thành** — đây là 2 test xác nhận đúng yêu cầu BR-69 (chỉ 1 lần vi phạm ở đây cũng đủ chặn go-live)
- [ ] Route `/tour-packages` không trùng route `/tours` đã tồn tại (grep `router.jsx` xác nhận)

---

*TDD-003 Frontend (Public) v1.0 — Tour Package Management, tạo 2026-07-02.*
