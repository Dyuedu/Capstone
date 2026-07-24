# Workflow: Booking & Contract Management

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Feature Module:** MF02 – Sales, Booking & Contract Management
**Last Updated:** 2026-06-30

---

## Tổng quan

Workflow này mô tả toàn bộ luồng thương mại từ khi SchoolRep gửi yêu cầu đặt tour đến khi TourInstance được xác nhận chính thức. Trạng thái booking phải chuyển tuần tự (BR-117).

**Booking Status Progression:**

```
DRAFT → PENDING → IN_CONSULTATION → PROPOSAL_SENT → ACCEPTED
      → CONTRACT_UPLOADED → CONTRACT_APPROVED → CONFIRMED
```

---

## Workflow Diagram

```mermaid
sequenceDiagram
    actor SCH as SchoolRep
    actor SAL as Sales Staff
    actor TM as Tour Manager
    participant SYS as System

    rect rgb(235, 245, 235)
        Note over SCH, SYS: PHASE 1 – Booking Request
        SCH->>SYS: Tạo Booking Request (chọn tour, số HS, ngày)
        SYS->>SYS: Validate: tour PUBLISHED, actor authenticated
        SYS->>SYS: Booking status = DRAFT → PENDING
        SYS->>SAL: Notification: Có booking request mới
    end

    rect rgb(235, 245, 255)
        Note over SAL, SYS: PHASE 2 – Consultation
        SAL->>SYS: Nhận booking, chuyển IN_CONSULTATION
        SAL->>SCH: Liên hệ tư vấn (ngoài hệ thống)
        SCH->>SYS: Upload Student Roster (Excel/CSV)
        SYS->>SYS: Validate roster: format, no duplicate (BR-05–07)
        SYS-->>SCH: Kết quả validation (lỗi theo từng dòng)
    end

    rect rgb(255, 248, 235)
        Note over SAL, SCH: PHASE 3 – Proposal
        SAL->>SYS: Tạo Proposal (giá, đặt cọc, hạn, điều khoản)
        SYS->>SYS: Validate: booking PENDING/IN_CONSULTATION (BR-08)
        SYS->>SYS: Booking status = PROPOSAL_SENT
        SYS->>SCH: Notification: Có đề xuất báo giá mới
      
        alt SchoolRep Chấp nhận
            SCH->>SYS: Accept Proposal
            SYS->>SYS: Proposal status = ACCEPTED (immutable – BR-112)
            SYS->>SYS: Booking status = ACCEPTED
            SYS->>SAL: Notification: Đề xuất được chấp nhận
        else SchoolRep Từ chối
            SCH->>SYS: Reject Proposal (kèm lý do)
            SYS->>SYS: Proposal status = VOID (BR-110)
            SYS->>SAL: Notification: Đề xuất bị từ chối
            SAL->>SYS: Tạo Proposal mới (BR-10: chỉ 1 active)
        else Proposal hết hạn
            SYS->>SYS: Auto-void nếu quá validUntil (BR-110)
        end
    end

    rect rgb(253, 242, 248)
        Note over SAL, TM: PHASE 4 – Contract
        SAL->>SYS: Upload Contract file (PDF → Cloudinary)
        SYS->>SYS: Booking status = CONTRACT_UPLOADED
        SAL->>SYS: Submit for Approval
        SYS->>TM: Notification: Hợp đồng chờ duyệt
      
        alt Tour Manager Duyệt
            TM->>SYS: Approve Contract (BR-12: TM only)
            SYS->>SYS: Contract status = APPROVED
            SYS->>SYS: Booking status = CONTRACT_APPROVED
            SYS->>SAL: Notification: Hợp đồng được duyệt
        else Tour Manager Từ chối
            TM->>SYS: Reject Contract (kèm lý do)
            SYS->>SYS: Contract status = REJECTED
            SYS->>SAL: Notification: Hợp đồng bị từ chối
        end
    end

    rect rgb(240, 255, 240)
        Note over TM, SYS: PHASE 5 – Tour Confirmation
        TM->>SYS: Confirm TourInstance (BR-13)
        SYS->>SYS: Check: proposal accepted ✓, contract approved ✓
        SYS->>SYS: TourInstance status = CONFIRMED
        SYS->>SYS: Booking status = CONFIRMED
        SYS->>SAL: Notification: Tour đã được xác nhận
        SYS->>SCH: Notification: Tour đã được xác nhận
        TM->>SYS: Assign Tour Operator Staff
        SYS->>SYS: Bắt đầu Operation Planning phase
    end
```

---

## State Machine – Booking Request

```mermaid
stateDiagram-v2
    [*] --> DRAFT: SchoolRep/Sales tạo booking

    DRAFT --> PENDING: Submit
    PENDING --> IN_CONSULTATION: Sales nhận xử lý
    IN_CONSULTATION --> PROPOSAL_SENT: Sales tạo proposal
    PROPOSAL_SENT --> ACCEPTED: SchoolRep accept proposal
    PROPOSAL_SENT --> IN_CONSULTATION: SchoolRep reject (proposal void)
    ACCEPTED --> CONTRACT_UPLOADED: Sales upload contract
    CONTRACT_UPLOADED --> CONTRACT_APPROVED: TM approve contract
    CONTRACT_UPLOADED --> ACCEPTED: TM reject contract
    CONTRACT_APPROVED --> CONFIRMED: TM confirm tour instance

    DRAFT --> CANCELLED: Hủy
    PENDING --> CANCELLED: Hủy
    IN_CONSULTATION --> CANCELLED: Hủy
    CONFIRMED --> [*]: Tour instance được tạo
```

---

## Invoice & Payment Sub-flow

```mermaid
flowchart LR
    CONFIRMED[TourInstance CONFIRMED] --> CREATE_INV[TM/Ops tạo Invoice]
    CREATE_INV --> ISSUED[Invoice ISSUED]
    ISSUED --> PAY1[Ghi nhận thanh toán đặt cọc]
    PAY1 --> PARTIAL[Invoice PARTIALLY_PAID]
    PARTIAL --> PAY2[Ghi nhận thanh toán đủ]
    PAY2 --> PAID[Invoice PAID]
  
    PAID -->|Refund| REFUND[Ghi nhận hoàn tiền]
    REFUND --> PAID
```

---

## Actors & Responsibilities

| Phase           | Actor chính                | Actor phụ       | Output                   |
| --------------- | --------------------------- | ---------------- | ------------------------ |
| Booking Request | SchoolRep hoặc Sales Staff | –               | BookingRequest (PENDING) |
| Consultation    | Sales Staff                 | SchoolRep        | Roster uploaded          |
| Proposal        | Sales Staff                 | SchoolRep        | Proposal (ACCEPTED)      |
| Contract        | Sales Staff + Tour Manager  | –               | Contract (APPROVED)      |
| Confirmation    | Tour Manager                | –               | TourInstance (CONFIRMED) |
| Invoice         | Tour Manager / Operator     | SchoolRep (view) | Invoice + Payments       |

---

## Business Rules Summary

| BR-ID     | Rule                                                      | Enforcement Point |
| --------- | --------------------------------------------------------- | ----------------- |
| BR-02     | Chỉ authenticated SchoolRep/Sales tạo booking           | Phase 1           |
| BR-05–07 | Roster validation                                         | Phase 2           |
| BR-08     | Proposal chỉ khi PENDING/IN_CONSULTATION                 | Phase 3           |
| BR-09     | Proposal đủ trường bắt buộc                         | Phase 3           |
| BR-10     | Chỉ 1 active proposal/booking                            | Phase 3           |
| BR-11     | Contract phải upload trước submit approval             | Phase 4           |
| BR-12     | Chỉ TM approve contract                                  | Phase 4           |
| BR-13     | Tour confirmed sau: proposal accepted + contract approved | Phase 5           |
| BR-49     | Sales Staff chỉ thấy booking của mình                 | Phase 1–4        |
| BR-74     | Invoice chỉ tạo cho CONFIRMED TourInstance              | Invoice sub-flow  |
| BR-110    | Proposal void khi reject/expire                           | Phase 3           |
| BR-112    | Accepted proposal bất biến                              | Phase 3           |
| BR-117    | Status transition tuần tự                               | All phases        |
| BR-118    | Log lịch sử mọi status transition                      | All phases        |
