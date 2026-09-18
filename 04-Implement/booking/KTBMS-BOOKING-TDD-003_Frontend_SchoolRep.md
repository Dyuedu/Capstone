# KTBMS-BOOKING-TDD-003 — Frontend Test Cases: School Representative

| Field | Value |
|---|---|
| **Document ID** | `KTBMS-BOOKING-TDD-003` |
| **Parent** | `KTBMS-BOOKING-TDD-000_Overview.md` |
| **Spec gốc** | `KTBMS-BOOKING-EDS-003_Frontend_SchoolRep.md` |
| **Test Framework** | React Testing Library (RTL) + MSW + Playwright |

---

> **⚠ BLOCKED khi implement:** `ventourkid-web` không có test infra (không `vitest`/RTL trong `package.json`) — chi tiết xem `KTBMS-BOOKING-TDD-002_Frontend_Sales.md` §Header. Toàn bộ test dưới đây ở trạng thái 🔴 chưa thể chạy.

> **⚠ Cập nhật 2026-07-29:** `BookingStatus` 9 giá trị (bỏ `CONTRACT_UPLOADED/CONTRACT_APPROVED`); School Rep có thể đính bản scan hợp đồng (`/contracts/:id/signed-file`). Xem `KTBMS-BOOKING-EDS-003` banner.

## 1. Component Unit Tests (RTL)

### BKG-FE-SCH-001 — `CreateBookingRequestPage`: `desiredTourDate` trong quá khứ → lỗi validate, không submit

```javascript
it('shows validation error when desiredTourDate is in the past', async () => {
  render(<CreateBookingRequestPage tourPackageId="pkg-1" />);
  fireEvent.change(screen.getByLabelText(/ngày tour dự kiến/i), { target: { value: '2020-01-01' } });
  fireEvent.click(screen.getByRole('button', { name: /gửi yêu cầu/i }));

  await waitFor(() => {
    expect(screen.getByText(/ngày tour phải sau ngày hiện tại/i)).toBeInTheDocument();
  });
  expect(mockCreateBooking).not.toHaveBeenCalled();
});
```

### BKG-FE-SCH-002 — `BookingListPage`: filter status hỗ trợ đủ 10 giá trị (khắc phục gap EDS-003 §5)

```javascript
it('renders all 10 booking status options in the filter select', () => {
  render(<BookingListPage />);
  fireEvent.mouseDown(screen.getByLabelText(/trạng thái/i));
  const expected = ['DRAFT','PENDING','IN_CONSULTATION','PROPOSAL_SENT','ACCEPTED',
    'CONTRACT_UPLOADED','CONTRACT_APPROVED','CONFIRMED','CANCELLED','COMPLETED'];
  expected.forEach(status => {
    expect(screen.getByRole('option', { name: new RegExp(status, 'i') })).toBeInTheDocument();
  });
});
```

### BKG-FE-SCH-003 — `BookingDetailPage`: tab "Đề xuất" chỉ hiện khi `status` thuộc tập `hasProposal` (EDS-003 §4.3)

```javascript
describe('BookingDetailPage proposal tab gating', () => {
  it.each([
    ['PROPOSAL_SENT', true], ['ACCEPTED', true], ['CONTRACT_UPLOADED', true],
    ['CONTRACT_APPROVED', true], ['CONFIRMED', true], ['COMPLETED', true],
    ['DRAFT', false], ['PENDING', false], ['IN_CONSULTATION', false], ['CANCELLED', false],
  ])('status=%s → proposal tab visible=%s', (status, visible) => {
    render(<BookingDetailPage booking={{ status }} />);
    const tab = screen.queryByRole('tab', { name: /đề xuất/i });
    if (visible) expect(tab).toBeInTheDocument(); else expect(tab).not.toBeInTheDocument();
  });
});
```

### BKG-FE-SCH-004 — `ProposalDecisionPage`: chọn "Từ chối" → `Lý do từ chối` PHẢI required trước khi submit (khắc phục gap EDS-003 §4.4)

```javascript
it('requires rejection reason before allowing submit', async () => {
  render(<ProposalDecisionPage bookingVersionId="v-1" />);
  fireEvent.click(screen.getByRole('button', { name: /từ chối đề xuất/i }));
  fireEvent.click(screen.getByRole('button', { name: /xác nhận từ chối/i }));

  await waitFor(() => {
    expect(screen.getByText(/lý do từ chối là bắt buộc/i)).toBeInTheDocument();
  });
  expect(mockRejectProposal).not.toHaveBeenCalled();
});
```

### BKG-FE-SCH-005 — `ProposalReviewPage`: cảnh báo số ngày còn lại tính đúng từ `proposalValidUntil`

```javascript
it('shows correct remaining-days warning', () => {
  const validUntil = addDays(new Date(), 10);
  render(<ProposalReviewPage proposal={{ proposalValidUntil: validUntil.toISOString() }} />);
  expect(screen.getByText(/còn 10 ngày/i)).toBeInTheDocument();
});
```

---

## 2. Frontend Integration Tests (MSW + RTL)

### BKG-FE-SCH-INT-001 — Chấp nhận proposal → điều hướng về `BookingDetailPage`, tab Đề xuất hiện read-only

```javascript
it('navigates back to booking detail with read-only proposal after accept', async () => {
  server.use(rest.patch('/api/v1/booking-versions/:id/accept', (req, res, ctx) =>
    res(ctx.json({ success: true, data: { id: 'v-1', status: 'ACCEPTED' } }))));

  render(<ProposalDecisionPage bookingVersionId="v-1" />, { wrapper: MemoryRouterWrapper });
  fireEvent.click(screen.getByRole('button', { name: /chấp nhận đề xuất/i }));
  fireEvent.click(screen.getByRole('button', { name: /xác nhận chấp nhận/i }));

  await waitFor(() => {
    expect(mockNavigate).toHaveBeenCalledWith(expect.stringContaining('/bookings/'));
  });
});
```

### BKG-FE-SCH-INT-002 — Submit booking request thành công → điều hướng `BookingDetailPage`, status hiển thị PENDING

```javascript
it('navigates to detail page with PENDING status after successful submit', async () => {
  server.use(rest.post('/api/v1/bookings', (req, res, ctx) =>
    res(ctx.status(201), ctx.json({ success: true, data: { id: 'new-booking', status: 'PENDING' } }))));

  render(<CreateBookingRequestPage tourPackageId="pkg-1" />, { wrapper: MemoryRouterWrapper });
  fillValidBookingRequestForm();
  fireEvent.click(screen.getByRole('button', { name: /gửi yêu cầu/i }));

  await waitFor(() => {
    expect(mockNavigate).toHaveBeenCalledWith('/school-rep/bookings/new-booking');
  });
});
```

---

## 3. E2E Tests (Playwright)

### BKG-FE-SCH-E2E-001 — School Rep: tạo booking request → xem trạng thái → xem & chấp nhận proposal

```javascript
test('school rep creates booking, views status, and accepts proposal', async ({ page }) => {
  await page.goto('/school-rep/tours/pkg-1/book');
  await page.fill('[data-testid="expected-student-count"]', '80');
  await page.selectOption('[data-testid="target-grade"]', 'Lớp 4');
  await page.fill('[data-testid="desired-tour-date"]', '2026-09-15');
  await page.click('[data-testid="submit-booking-request"]');
  await expect(page).toHaveURL(/\/school-rep\/bookings\//);
  await expect(page.locator('[data-testid="booking-status"]')).toHaveText('Chờ xử lý');

  // (giả lập Sales đã tạo proposal ở bước khác)
  await page.reload();
  await page.click('[data-testid="tab-proposal"]');
  await page.click('[data-testid="review-proposal"]');
  await page.click('[data-testid="respond-proposal"]');
  await page.click('[data-testid="accept-proposal"]');
  await page.click('[data-testid="confirm-accept"]');
  await expect(page.locator('[data-testid="booking-status"]')).toHaveText('Đã chấp nhận');
});
```

---
*TDD-003 Frontend (School Representative) v1.0 — tạo 2026-07-02.*
