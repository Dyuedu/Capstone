# KTBMS-BOOKING-TDD-002 — Frontend Test Cases: Sales Staff

| Field | Value |
|---|---|
| **Document ID** | `KTBMS-BOOKING-TDD-002` |
| **Parent** | `KTBMS-BOOKING-TDD-000_Overview.md` |
| **Spec gốc** | `KTBMS-BOOKING-EDS-002_Frontend_Sales.md` |
| **Test Framework** | React Testing Library (RTL) + MSW + Playwright |

---

> **⚠ BLOCKED khi implement (chưa đổi khi tài liệu này duyệt):** `ventourkid-web` hiện **không có test infra nào** (không `vitest`/`jest`/`@testing-library/react` trong `package.json`) — toàn bộ test case dưới đây ở trạng thái 🔴 chưa thể chạy, không phải chỉ chưa viết. Quyết định: bỏ qua test tự động FE cho scope hiện tại, ghi nhận là gap cần Tech Lead xác nhận trước khi setup test runner. Xem thêm ghi chú UI redesign (MUI→Tailwind) trong `KTBMS-BOOKING-EDS-002_Frontend_Sales.md` §Header — `BookingStatusPill` ở BKG-FE-SAL-001 dưới đây **không tồn tại**, component thật là `shared/components/ui/StatusPill.jsx` (dùng chung toàn app, không riêng cho booking).

> **⚠ Cập nhật 2026-07-29:** vòng đời hợp đồng đã đổi (ADR-ALT-02) — test contract nên bám `submit-review`/`finalize` (Sales confirm), `ContractStatus` DRAFT/PENDING_REVIEW/APPROVED_FOR_SIGNING/SIGNED/REJECTED; `BookingStatus` 9 giá trị. Xem `KTBMS-BOOKING-EDS-002` banner.

## 1. Component Unit Tests (RTL)

### BKG-FE-SAL-001 — `BookingStatusPill` render đủ 10 trạng thái (khắc phục gap L2/EDS-002 §5)

```javascript
// BookingStatusPill.test.jsx
describe('BookingStatusPill', () => {
  const cases = [
    ['DRAFT', 'Nháp'], ['PENDING', 'Chờ xử lý'], ['IN_CONSULTATION', 'Đang tư vấn'],
    ['PROPOSAL_SENT', 'Đã gửi đề xuất'], ['ACCEPTED', 'Đã chấp nhận'],
    ['CONTRACT_UPLOADED', 'Chờ duyệt hợp đồng'], ['CONTRACT_APPROVED', 'Hợp đồng đã duyệt'],
    ['CONFIRMED', 'Đã xác nhận'], ['CANCELLED', 'Đã huỷ'], ['COMPLETED', 'Hoàn thành'],
  ];
  it.each(cases)('renders %s with correct label', (status, label) => {
    render(<BookingStatusPill status={status} />);
    expect(screen.getByText(label)).toBeInTheDocument();
  });
});
```

### BKG-FE-SAL-002 — `BookingDetailPage`: nút "Upload hợp đồng" CHỈ hiện khi `status === 'ACCEPTED'` (khắc phục gap EDS-002 §4.2)

```javascript
// BookingDetailPage.test.jsx
it('shows upload-contract CTA only when status is ACCEPTED', () => {
  render(<BookingDetailPage booking={{ status: 'ACCEPTED' }} />);
  expect(screen.getByRole('button', { name: /upload hợp đồng/i })).toBeInTheDocument();
});

it('hides upload-contract CTA when status is PROPOSAL_SENT', () => {
  render(<BookingDetailPage booking={{ status: 'PROPOSAL_SENT' }} />);
  expect(screen.queryByRole('button', { name: /upload hợp đồng/i })).not.toBeInTheDocument();
});
```

### BKG-FE-SAL-003 — `CreateProposalPage`: submit thiếu `paymentTerms` → lỗi validate zod, không gọi API (BR-09)

```javascript
it('shows validation error and blocks submit when paymentTerms empty', async () => {
  render(<CreateProposalPage bookingId="booking-1" />);
  fireEvent.change(screen.getByLabelText(/giá ước tính/i), { target: { value: '850000' } });
  fireEvent.change(screen.getByLabelText(/đặt cọc/i), { target: { value: '2040000' } });
  fireEvent.click(screen.getByRole('button', { name: /gửi đề xuất/i }));

  await waitFor(() => {
    expect(screen.getByText(/điều khoản thanh toán.*bắt buộc/i)).toBeInTheDocument();
  });
  expect(mockCreateProposal).not.toHaveBeenCalled();
});
```

### BKG-FE-SAL-004 — `UploadContractPage`: file không phải PDF → lỗi + nút disabled (BR-61)

```javascript
it('rejects non-PDF file with error and disables continue button', async () => {
  render(<UploadContractPage bookingVersionId="v-1" />);
  const input = screen.getByLabelText(/chọn file/i);
  const badFile = new File(['x'], 'contract.docx', { type: 'application/vnd.openxmlformats' });
  fireEvent.change(input, { target: { files: [badFile] } });

  await waitFor(() => {
    expect(screen.getByText(/chỉ chấp nhận.*pdf/i)).toBeInTheDocument();
  });
  expect(screen.getByRole('button', { name: /tiếp tục/i })).toBeDisabled();
});
```

---

## 2. Frontend Integration Tests (MSW + RTL)

### BKG-FE-SAL-INT-001 — Submit proposal → API `409 BKG_PROPOSAL_ALREADY_ACTIVE` → hiển thị toast, không điều hướng

```javascript
const server = setupServer(
  rest.post('/api/v1/bookings/:id/versions', (req, res, ctx) =>
    res(ctx.status(409), ctx.json({
      success: false, code: 'BKG_PROPOSAL_ALREADY_ACTIVE',
      message: 'An active proposal already exists for this booking', status: 409,
    }))
  )
);

it('shows conflict toast and stays on form when proposal already active', async () => {
  render(<CreateProposalPage bookingId="booking-1" />, { wrapper: MemoryRouterWrapper });
  fillValidProposalForm();
  fireEvent.click(screen.getByRole('button', { name: /gửi đề xuất/i }));

  await waitFor(() => {
    expect(screen.getByText(/đã có đề xuất đang hoạt động/i)).toBeInTheDocument();
  });
  expect(mockNavigate).not.toHaveBeenCalled();
});
```

### BKG-FE-SAL-INT-002 — Claim booking → status pill cập nhật `IN_CONSULTATION` không cần reload

```javascript
it('updates status pill to IN_CONSULTATION after claim without full reload', async () => {
  server.use(rest.patch('/api/v1/bookings/:id/claim', (req, res, ctx) =>
    res(ctx.json({ success: true, data: { id: 'booking-1', status: 'IN_CONSULTATION' } }))));

  render(<BookingDetailPage bookingId="booking-1" />);
  fireEvent.click(screen.getByRole('button', { name: /nhận xử lý/i }));

  await waitFor(() => {
    expect(screen.getByText('Đang tư vấn')).toBeInTheDocument();
  });
});
```

---

## 3. E2E Tests (Playwright) — *cần xác nhận Playwright đã cài trong `ventourkid-web`, xem TDD-000 §7*

### BKG-FE-SAL-E2E-001 — Sales Staff: nhận booking → tạo proposal → upload hợp đồng → submit duyệt

```javascript
// booking-sales-flow.spec.js
test('sales staff claims booking, creates proposal, uploads and submits contract', async ({ page }) => {
  await page.goto('/sales/bookings');
  await page.click('[data-testid="booking-row-PENDING"]');
  await page.click('[data-testid="claim-booking"]');
  await expect(page.locator('[data-testid="booking-status"]')).toHaveText('Đang tư vấn');

  await page.click('[data-testid="create-proposal"]');
  await page.fill('[data-testid="price-per-student"]', '850000');
  await page.fill('[data-testid="deposit-amount"]', '20400000');
  await page.fill('[data-testid="payment-due-date"]', '2026-07-31');
  await page.fill('[data-testid="payment-terms"]', '30% đặt cọc, 70% trước ngày khởi hành 7 ngày');
  await page.click('[data-testid="submit-proposal"]');
  await expect(page).toHaveURL(/\/sales\/bookings\/.+\/proposal$/);

  // (giả lập School Rep đã accept ở bước khác) → điều hướng thẳng tới upload sau khi ACCEPTED
  await page.goto(page.url().replace('/proposal', '/contract/upload'));
  await page.setInputFiles('[data-testid="contract-file"]', {
    name: 'hop-dong.pdf', mimeType: 'application/pdf', buffer: Buffer.from('%PDF-1.4 fake'),
  });
  await page.click('[data-testid="continue-to-submit"]');
  await page.click('[data-testid="submit-for-approval"]');
  await expect(page.locator('[data-testid="submit-success"]')).toBeVisible();
});
```

---
*TDD-002 Frontend (Sales) v1.0 — tạo 2026-07-02.*
