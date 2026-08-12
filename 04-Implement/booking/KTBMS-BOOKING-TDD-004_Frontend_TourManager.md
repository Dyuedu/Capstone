# KTBMS-BOOKING-TDD-004 — Frontend Test Cases: Tour Manager

| Field | Value |
|---|---|
| **Document ID** | `KTBMS-BOOKING-TDD-004` |
| **Parent** | `KTBMS-BOOKING-TDD-000_Overview.md` |
| **Spec gốc** | `KTBMS-BOOKING-EDS-004_Frontend_TourManager.md` |
| **Test Framework** | React Testing Library (RTL) + MSW + Playwright |

---

> **⚠ BLOCKED khi implement:** `ventourkid-web` không có test infra (không `vitest`/RTL trong `package.json`) — chi tiết xem `KTBMS-BOOKING-TDD-002_Frontend_Sales.md` §Header. Toàn bộ test dưới đây ở trạng thái 🔴 chưa thể chạy.

> **⚠ Cập nhật 2026-07-29:** TM chỉ duyệt NỘI DUNG trước ký (ADR-ALT-02) — `PendingContractsPage` lọc `PENDING_REVIEW`; `approve`→`APPROVED_FOR_SIGNING`; `reject`→`DRAFT`. **KHÔNG có `ConfirmTourInstancePage`** (booking confirm do Sales `finalize`). Xem `KTBMS-BOOKING-EDS-004` banner.

## 1. Component Unit Tests (RTL)

### BKG-FE-TM-001 — `PendingContractsPage`: filter đúng theo `Contract.status === 'SUBMITTED'` (khắc phục gap EDS-004 §4.1)

```javascript
it('lists only contracts with status SUBMITTED, not booking.status literal', () => {
  const contracts = [
    { id: 'c1', status: 'SUBMITTED', schoolName: 'THCS Đống Đa' },
    { id: 'c2', status: 'DRAFT', schoolName: 'THCS Ba Đình' },       // chưa submit — không hiện
    { id: 'c3', status: 'APPROVED', schoolName: 'THPT Chu Văn An' }, // đã duyệt — không hiện
  ];
  render(<PendingContractsPage contracts={contracts} />);

  expect(screen.getByText('THCS Đống Đa')).toBeInTheDocument();
  expect(screen.queryByText('THCS Ba Đình')).not.toBeInTheDocument();
  expect(screen.queryByText('THPT Chu Văn An')).not.toBeInTheDocument();
});
```

### BKG-FE-TM-002 — `PendingContractsPage`: `EmptyState` khi không có hợp đồng nào `SUBMITTED`

```javascript
it('shows empty state when no submitted contracts', () => {
  render(<PendingContractsPage contracts={[]} />);
  expect(screen.getByText(/không có hợp đồng nào chờ duyệt/i)).toBeInTheDocument();
});
```

### BKG-FE-TM-003 — `ContractReviewPage`: chọn "Từ chối" → `Lý do từ chối` PHẢI required (khắc phục gap tương tự EDS-003)

```javascript
it('requires rejection reason before submitting contract rejection', async () => {
  render(<ContractReviewPage contractId="c-1" />);
  fireEvent.click(screen.getByRole('button', { name: /từ chối/i }));
  fireEvent.click(screen.getByRole('button', { name: /gửi từ chối/i }));

  await waitFor(() => {
    expect(screen.getByText(/lý do từ chối là bắt buộc/i)).toBeInTheDocument();
  });
  expect(mockRejectContract).not.toHaveBeenCalled();
});
```

### BKG-FE-TM-004 — `ConfirmTourInstancePage`: chặn truy cập trực tiếp khi `Contract.status !== 'APPROVED'` (EDS-004 §3.3 "Quan trọng")

```javascript
it('redirects to ContractReviewPage when contract is not yet approved', async () => {
  server.use(rest.patch('/api/v1/bookings/:id/confirm', (req, res, ctx) =>
    res(ctx.json({ success: false, code: 'BKG_CONTRACT_NOT_APPROVED', status: 409 }))));

  render(<ConfirmTourInstancePage bookingId="booking-1" contractId="c-1" />, { wrapper: MemoryRouterWrapper });
  fireEvent.click(screen.getByRole('button', { name: /xác nhận tour chính thức/i }));

  await waitFor(() => {
    expect(screen.getByText(/hợp đồng chưa được duyệt/i)).toBeInTheDocument();
    expect(mockNavigate).toHaveBeenCalledWith(expect.stringContaining('/review'));
  });
});
```

---

## 2. Frontend Integration Tests (MSW + RTL)

### BKG-FE-TM-INT-001 — Duyệt hợp đồng → điều hướng `ConfirmTourInstancePage`

```javascript
it('navigates to ConfirmTourInstancePage after approving contract', async () => {
  server.use(rest.patch('/api/v1/contracts/:id/approve', (req, res, ctx) =>
    res(ctx.json({ success: true, data: { id: 'c-1', status: 'APPROVED' } }))));

  render(<ContractReviewPage contractId="c-1" />, { wrapper: MemoryRouterWrapper });
  fireEvent.click(screen.getByRole('button', { name: /duyệt hợp đồng/i }));

  await waitFor(() => {
    expect(mockNavigate).toHaveBeenCalledWith(expect.stringContaining('/confirm'));
  });
});
```

### BKG-FE-TM-INT-002 — Xác nhận Tour Instance thành công → booking status hiển thị CONFIRMED

```javascript
it('shows CONFIRMED status after successful tour instance confirmation', async () => {
  server.use(rest.patch('/api/v1/bookings/:id/confirm', (req, res, ctx) =>
    res(ctx.json({ success: true, data: { id: 'booking-1', status: 'CONFIRMED' } }))));

  render(<ConfirmTourInstancePage bookingId="booking-1" contractId="c-1" />);
  fireEvent.click(screen.getByRole('button', { name: /xác nhận tour chính thức/i }));

  await waitFor(() => {
    expect(screen.getByText('Đã xác nhận')).toBeInTheDocument();
  });
});
```

---

## 3. E2E Tests (Playwright)

### BKG-FE-TM-E2E-001 — Tour Manager: duyệt hợp đồng → xác nhận Tour Instance

```javascript
test('tour manager approves contract and confirms tour instance', async ({ page }) => {
  await page.goto('/tour-manager/contracts');
  await page.click('[data-testid="contract-row-SUBMITTED"]');
  await expect(page.locator('[data-testid="contract-file-preview"]')).toBeVisible();
  await page.click('[data-testid="approve-contract"]');

  await expect(page).toHaveURL(/\/confirm$/);
  await expect(page.locator('[data-testid="confirm-checklist"]')).toContainText('Hợp đồng đã duyệt');
  await page.click('[data-testid="confirm-tour-instance"]');
  await expect(page.locator('[data-testid="booking-status"]')).toHaveText('Đã xác nhận');
});
```

### BKG-FE-TM-E2E-002 — Tour Manager: từ chối hợp đồng → booking quay lại ACCEPTED, không thấy nút xác nhận

```javascript
test('tour manager rejects contract, booking reverts to ACCEPTED', async ({ page }) => {
  await page.goto('/tour-manager/contracts/c-1/review');
  await page.click('[data-testid="reject-contract"]');
  await page.fill('[data-testid="rejection-reason"]', 'Thiếu chữ ký trang 2');
  await page.click('[data-testid="submit-rejection"]');

  await expect(page).toHaveURL('/tour-manager/contracts');
  await expect(page.locator('[data-testid="contract-row-c-1"]')).toHaveCount(0); // không còn SUBMITTED
});
```

---
*TDD-004 Frontend (Tour Manager) v1.0 — tạo 2026-07-02.*
